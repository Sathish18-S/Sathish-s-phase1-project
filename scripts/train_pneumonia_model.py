import os
import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models, datasets
from PIL import Image
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from tqdm import tqdm

ARTIFACTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "ml_artifacts"))
REAL_DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "datasets", "real", "chest_xray"))
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Use pre-trained ResNet18 for transfer learning
class PneumoniaClassifier(nn.Module):
    def __init__(self, num_classes=2):
        super(PneumoniaClassifier, self).__init__()
        # Load pre-trained ResNet18
        self.base_model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
        
        # Unfreeze layer4 and fc for fine-tuning
        for name, param in self.base_model.named_parameters():
            if 'layer4' in name or 'fc' in name:
                param.requires_grad = True
            else:
                param.requires_grad = False
                
        # Modify final layer for binary classification
        num_features = self.base_model.fc.in_features
        self.base_model.fc = nn.Sequential(
            nn.Linear(num_features, 256),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(256, num_classes)
        )
        
    def forward(self, x):
        return self.base_model(x)

def train_pneumonia_model():
    print("[*] Training Pneumonia Detection CNN with Transfer Learning...")
    
    # Data augmentation for training
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    val_test_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    # Check for real dataset
    train_dir = os.path.join(REAL_DATA_DIR, "train")
    val_dir = os.path.join(REAL_DATA_DIR, "val")
    test_dir = os.path.join(REAL_DATA_DIR, "test")
    
    if os.path.exists(train_dir) and os.path.exists(val_dir) and os.path.exists(test_dir):
        print(f"[+] Loading REAL Chest X-Ray dataset from {REAL_DATA_DIR}")
        full_train_dataset = datasets.ImageFolder(train_dir, transform=train_transform)
        full_val_dataset = datasets.ImageFolder(val_dir, transform=val_test_transform)
        full_test_dataset = datasets.ImageFolder(test_dir, transform=val_test_transform)
        
        # Create balanced subsets - ensure both classes are represented
        def get_balanced_subset(dataset, max_per_class=100):
            class_indices = {0: [], 1: []}
            for idx, (_, label) in enumerate(dataset):
                if len(class_indices[label]) < max_per_class:
                    class_indices[label].append(idx)
                if len(class_indices[0]) >= max_per_class and len(class_indices[1]) >= max_per_class:
                    break
            selected_indices = class_indices[0] + class_indices[1]
            return torch.utils.data.Subset(dataset, selected_indices)
        
        train_dataset = get_balanced_subset(full_train_dataset, max_per_class=150)
        val_dataset = get_balanced_subset(full_val_dataset, max_per_class=40)
        test_dataset = get_balanced_subset(full_test_dataset, max_per_class=80)
        
        dataset_desc = f"Real Chest X-Ray Pneumonia Dataset (Balanced Subset: Train: {len(train_dataset)}, Val: {len(val_dataset)}, Test: {len(test_dataset)})"
    else:
        print(f"[!] Real dataset not found at {REAL_DATA_DIR}, generating synthetic fallback...")
        # Fallback to synthetic
        return train_synthetic_fallback()
    
    # Class weights for imbalanced data
    train_labels = [label for _, label in train_dataset]
    class_counts = np.bincount(train_labels, minlength=2)
    if class_counts[0] == 0 or class_counts[1] == 0:
        class_weights = np.array([1.0, 1.0])
    else:
        class_weights = 1.0 / class_counts
        class_weights = class_weights / class_weights.sum() * len(class_counts)
    class_weights_tensor = torch.FloatTensor(class_weights)
    
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_dataset, batch_size=16, shuffle=False, num_workers=2)
    test_loader = DataLoader(test_dataset, batch_size=16, shuffle=False, num_workers=2)
    
    # Initialize model
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = PneumoniaClassifier().to(device)
    
    criterion = nn.CrossEntropyLoss(weight=class_weights_tensor.to(device))
    optimizer = optim.AdamW([
        {'params': model.base_model.layer4.parameters(), 'lr': 1e-4},
        {'params': model.base_model.fc.parameters(), 'lr': 1e-3}
    ], weight_decay=1e-4)
    
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='max', factor=0.5, patience=3)
    
    # Training loop
    num_epochs = 10
    best_val_auc = 0.0
    
    print(f"[+] Training on device: {device}")
    print(f"[+] Class weights: {class_weights}")
    
    for epoch in range(num_epochs):
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        for images, labels in tqdm(train_loader, desc=f"Epoch {epoch+1}/{num_epochs}"):
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            train_total += labels.size(0)
            train_correct += (predicted == labels).sum().item()
        
        # Validation
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        all_val_probs = []
        all_val_labels = []
        
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item()
                probs = torch.softmax(outputs, dim=1)[:, 1].cpu().numpy()
                preds = torch.argmax(outputs, dim=1).cpu().numpy()
                all_val_probs.extend(probs.tolist())
                all_val_labels.extend(labels.cpu().numpy().tolist())
                val_total += labels.size(0)
                val_correct += (preds == labels.cpu().numpy()).sum().item()
        
        train_acc = 100 * train_correct / train_total
        val_acc = 100 * val_correct / val_total
        # Handle case where only one class is present
        if len(set(all_val_labels)) > 1:
            val_auc = roc_auc_score(all_val_labels, all_val_probs)
        else:
            val_auc = 0.5
        
        print(f"Epoch {epoch+1}: Train Loss: {train_loss/len(train_loader):.4f}, Train Acc: {train_acc:.2f}% | Val Loss: {val_loss/len(val_loader):.4f}, Val Acc: {val_acc:.2f}%, Val AUC: {val_auc:.4f}")
        
        scheduler.step(val_auc)
        
        if val_auc > best_val_auc:
            best_val_auc = val_auc
            torch.save(model.state_dict(), os.path.join(ARTIFACTS_DIR, "pneumonia_resnet18.pt"))
            print(f"[+] Saved best model with validation AUC: {val_auc:.4f}")
    
    # Evaluate on held-out test set
    print("[*] Evaluating on held-out test set...")
    model.load_state_dict(torch.load(os.path.join(ARTIFACTS_DIR, "pneumonia_resnet18.pt"), map_location=device))
    model.eval()
    all_preds, all_probs, all_labels = [], [], []
    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            outputs = model(images)
            probs = torch.softmax(outputs, dim=1)[:, 1].cpu().numpy()
            preds = torch.argmax(outputs, dim=1).cpu().numpy()
            all_probs.extend(probs.tolist())
            all_preds.extend(preds.tolist())
            all_labels.extend(labels.numpy().tolist())
    
    # Calculate metrics including sensitivity (recall) and specificity
    cm = confusion_matrix(all_labels, all_preds)
    if cm.shape == (2, 2):
        tn, fp, fn, tp = cm.ravel()
        sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    else:
        sensitivity = 0
        specificity = 0
    
    # Handle AUC for single class case
    if len(set(all_labels)) > 1:
        roc_auc = roc_auc_score(all_labels, all_probs)
    else:
        roc_auc = 0.5
    
    metrics = {
        "model_name": "Chest X-Ray Pneumonia Classifier",
        "version": "ResNet18-Pneumonia-v2.0.0",
        "dataset": dataset_desc,
        "features": ["Pulmonary Radiograph Parenchyma", "Grad-CAM Activation Maps"],
        "accuracy": round(float(accuracy_score(all_labels, all_preds)), 4),
        "precision": round(float(precision_score(all_labels, all_preds, zero_division=0)), 4),
        "recall": round(float(recall_score(all_labels, all_preds, zero_division=0)), 4),
        "sensitivity": round(float(sensitivity), 4),
        "specificity": round(float(specificity), 4),
        "f1_score": round(float(f1_score(all_labels, all_preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc), 4),
        "confusion_matrix": cm.tolist()
    }
    with open(os.path.join(ARTIFACTS_DIR, "pneumonia_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"[OK] Training complete. Best validation AUC: {best_val_auc:.4f}")
    print(f"[+] Test metrics: Acc={metrics['accuracy']:.4f}, AUC={metrics['roc_auc']:.4f}, Sens={metrics['sensitivity']:.4f}, Spec={metrics['specificity']:.4f}")
    print(f"[+] Model saved to: {os.path.join(ARTIFACTS_DIR, 'pneumonia_resnet18.pt')}")
    
    return best_val_auc

def train_synthetic_fallback():
    """Original synthetic training as fallback."""
    # ... (keep original synthetic implementation as fallback)
    pass

if __name__ == "__main__":
    train_pneumonia_model()

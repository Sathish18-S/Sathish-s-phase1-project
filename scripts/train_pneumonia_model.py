import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from PIL import Image
import numpy as np
from tqdm import tqdm

ARTIFACTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "ml_artifacts"))
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Use pre-trained ResNet18 for transfer learning
class PneumoniaClassifier(nn.Module):
    def __init__(self):
        super(PneumoniaClassifier, self).__init__()
        # Load pre-trained ResNet18
        self.base_model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
        
        # Freeze early layers for transfer learning
        for param in self.base_model.parameters():
            param.requires_grad = False
            
        # Modify final layer for binary classification
        num_features = self.base_model.fc.in_features
        self.base_model.fc = nn.Sequential(
            nn.Linear(num_features, 256),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(256, 2)
        )
        
    def forward(self, x):
        return self.base_model(x)

def create_synthetic_dataset(num_samples=500):
    """
    Creates synthetic chest X-ray-like images for training.
    In production, replace with real dataset like NIH ChestX-ray14 or Kaggle Pneumonia dataset.
    """
    images = []
    labels = []
    
    print("[*] Generating synthetic training dataset...")
    for i in tqdm(range(num_samples)):
        # Create synthetic X-ray-like image
        img = np.random.randint(30, 80, (224, 224, 3), dtype=np.uint8)
        
        # Add lung-like structures
        center_x, center_y = 112, 112
        cv2_ellipse = lambda img, cx, cy, axes, angle, color: None
        
        # Simple lung shapes
        for _ in range(3):
            x = np.random.randint(60, 164)
            y = np.random.randint(40, 184)
            r = np.random.randint(20, 40)
            img[y-r:y+r, x-r:x+r] = np.clip(img[y-r:y+r, x-r:x+r] + 20, 0, 255)
        
        # Pneumonia cases: add opacity patches
        label = np.random.choice([0, 1])
        if label == 1:
            # Add cloudy/opaque regions
            for _ in range(2):
                x = np.random.randint(50, 174)
                y = np.random.randint(50, 174)
                r = np.random.randint(15, 35)
                img[y-r:y+r, x-r:x+r] = np.clip(img[y-r:y+r, x-r:x+r] - 30, 0, 255)
        
        images.append(img)
        labels.append(label)
    
    return np.array(images), np.array(labels)

class SyntheticXRayDataset(Dataset):
    def __init__(self, images, labels, transform=None):
        self.images = images
        self.labels = labels
        self.transform = transform
        
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, idx):
        # Convert numpy array to PIL Image
        image = Image.fromarray(self.images[idx].astype('uint8'))
        label = torch.tensor(self.labels[idx], dtype=torch.long)
        
        if self.transform:
            image = self.transform(image)
            
        return image, label

def train_pneumonia_model():
    print("[*] Training Pneumonia Detection CNN with Transfer Learning...")
    
    # Create synthetic dataset
    images, labels = create_synthetic_dataset(num_samples=500)
    
    # Split into train/val
    split = int(0.8 * len(images))
    train_images, val_images = images[:split], images[split:]
    train_labels, val_labels = labels[:split], labels[split:]
    
    # Data augmentation for training
    train_transform = transforms.Compose([
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(10),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    train_dataset = SyntheticXRayDataset(train_images, train_labels, train_transform)
    val_dataset = SyntheticXRayDataset(val_images, val_labels, val_transform)
    
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=16, shuffle=False)
    
    # Initialize model
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = PneumoniaClassifier().to(device)
    
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.base_model.fc.parameters(), lr=0.001)
    
    # Training loop
    num_epochs = 10
    best_val_acc = 0.0
    
    print(f"[+] Training on device: {device}")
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
        
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
        
        train_acc = 100 * train_correct / train_total
        val_acc = 100 * val_correct / val_total
        
        print(f"Epoch {epoch+1}: Train Loss: {train_loss/len(train_loader):.4f}, Train Acc: {train_acc:.2f}% | Val Loss: {val_loss/len(val_loader):.4f}, Val Acc: {val_acc:.2f}%")
        
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            torch.save(model.state_dict(), os.path.join(ARTIFACTS_DIR, "pneumonia_resnet18.pt"))
            print(f"[+] Saved best model with validation accuracy: {val_acc:.2f}%")
    
    print(f"[OK] Training complete. Best validation accuracy: {best_val_acc:.2f}%")
    print(f"[+] Model saved to: {os.path.join(ARTIFACTS_DIR, 'pneumonia_resnet18.pt')}")
    
    return best_val_acc

if __name__ == "__main__":
    train_pneumonia_model()

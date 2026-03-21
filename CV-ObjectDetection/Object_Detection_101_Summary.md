# Object Detection 101 Course - Knowledge Summary

## Introduction

**Course Overview:**
- A comprehensive course on object detection with 4 real-world projects
- Covers both theory and practical implementation
- Designed for beginners with step-by-step guidance
- An information-dense course that maximizes knowledge without wasting time
- Custom object detection can solve real-world problems and can be completed over a weekend
- Uses NVIDIA's 3080 Ti graphics card for GPU acceleration





## Chapter 1 - What is Object Detection?

### Definition
Object detection is a computer vision technique for locating objects in an image or video. It provides two key pieces of information:
1. **Bounding box information** - The location of objects in the image
2. **Classification** - The type/class of the detected object



### Comparison with Related Techniques

**Object Classification vs Object Detection vs Object Segmentation:**

| Technique | Description | Output | Computational Cost |
|-----------|-------------|--------|------------------|
| **Classification** | Identifies what type of object is present in the entire image | Single class | Low |
| **Detection** | Identifies and locates objects in an image | Multiple bounding boxes with classes | Medium |
| **Segmentation** | Identifies and separates distinct objects on a pixel level | Exact shape of objects | High |

- Object detection is the most popular choice for most computer vision applications due to its balance between accuracy and computational efficiency
- If you need pixel-level accuracy, use segmentation; if you just need to know what's in the image, use classification; if you need to know where objects are, use detection

---





## Chapter 2 - A Brief History

### Timeline of Object Detection

**1970s**

- Initial research on automated object detection methods
- Based on simple features like edges and corners

**2001 - Viola Jones Algorithm**
- First real object detection method
- Used sliding windows to search for Haar-like features (rectangular features)
- Became popular because it ran in real-time
- Long-term usage: Face detection in smartphones and cameras

**2005 - Histogram of Oriented Gradients (HOG)**

- Focused on the shape of objects
- Extracted gradient and orientation of edges
- Mostly used for human detection in images

**2012 - Deep Learning Revolution**
- AlexNet won the ImageNet Large-Scale Vision Recognition Challenge
- Demonstrated the power of Convolutional Neural Networks (CNNs)
- Started the deep learning era in computer vision

**2012-2015 - Region-Based Methods**
- **RCNN (Regions with CNN)**: Used selective regions to apply classifiers
  - Good results but slow
- **Fast RCNN**: Faster version, but still not real-time
- **Faster RCNN**: Further improvements, but still not real-time

**2015 - YOLO (You Only Look Once) - The Breakthrough**
- Revolutionary approach: Single pass of input image for predictions
- Outperformed all other models
- Achieved real-time object detection
- More efficient than RCNN methods (which used multiple iterations)
- Based on convolutional layers but with a single-pass strategy

**Post-2015 - YOLO Evolution**
- Multiple versions released frequently (YOLO v2, v3, v4, v5, v8, etc.)
- Each iteration brings improvements but previous versions remain viable
- Changes between versions not always drastically different (similar to smartphone design iterations)

---





## Chapter 3 - Performance Evaluation Metrics

### IoU (Intersection over Union)

**Purpose:** Measures how good the localization of bounding boxes is

**Definition:** Ratio between the area of intersection and the area of union of bounding boxes

**Calculation:**

```
IoU = Area of Intersection / Area of Union
```

<img src="https://framerusercontent.com/images/Dzpkrkzlq8W4pwHnfcoukNZNM.webp?width=1300&height=952" style="zoom: 50%;" />

**Value Range:** 0 to 1

- **IoU = 1**: Perfect detection (boxes completely overlap)
- **IoU = 0**: No overlap between predicted and ground truth boxes
- **0 < IoU < 1**: Partial overlap

<img src="https://framerusercontent.com/images/sbZ3R92a503xZEedfPFEhgpxs.webp?width=1300&height=668" style="zoom: 50%;" />

[Intersection over Union (IoU): Definition, Calculation, Code](https://www.v7labs.com/blog/intersection-over-union-guide)



### Confusion Matrix

**Components:**

| | Predicted Positive | Predicted Negative |
|---|---|---|
| **Actually Positive** | True Positive (TP) | False Negative (FN) |
| **Actually Negative** | False Positive (FP) | True Negative (TN) |

**Definition:**

- **True Positive (TP)**: Model correctly predicted a positive class
- **False Positive (FP)**: Model incorrectly predicted positive when it was negative
- **False Negative (FN)**: Model failed to detect a positive class
- **True Negative (TN)**: Model correctly predicted negative (usually background, not used in metrics)



### Precision and Recall

**Precision:** Accuracy of positive predictions
```
Precision = TP / (TP + FP)
```
- Answers: "Of the objects I detected, how many were correct?"
- High precision means fewer false alarms

**Recall:** Ability to find all positive instances
```
Recall = TP / (TP + FN)
```
- Answers: "Of all the objects that exist, how many did I find?"
- High recall means fewer missed detections



### Average Precision (AP) and Mean Average Precision (mAP)

**Average Precision (AP):**
- Precision-Recall Curve: Area under the PR curve
- Combines both Precision and Recall into one metric
- Calculated for each class separately

**Mean Average Precision (mAP):**
- Mean of all AP values across all classes
- For multi-class detection, take the average of all class precisions
- Most important evaluation metric for multi-class object detection

---





## Chapter 4 - Installations

### Step 1: Download Python

**Important Notes:**
- Do NOT download the latest version (may have bugs or issues)
- Download a stable version (one or two versions below the latest)
- Check long-term support (LTS) information on python.org
- Example: Python 3.10 is more stable than Python 3.11 (latest)

**Installation Steps:**
1. Go to python.org → Downloads
2. Click "All Releases"
3. Select a stable version (e.g., Python 3.10.9)
4. Download Windows 64-bit installer
5. **Important**: Check "Add python.exe to PATH" during installation
6. Complete the installation

**Multiple Python Versions:**
- You can install multiple Python versions on the same machine
- Use virtual environments to isolate projects
- Each project can use a different Python version
- This helps identify which version works best for your project



### Step 2: Install PyCharm (IDE)

**What is an IDE?**
- Integrated Development Environment
- Enhanced text editor with code help, bug fixing, and error detection

**Installation:**
1. Go to jetbrains.com/pycharm
2. Download Community Edition (free) or Professional (paid)
3. Run installer → Next → Associate .py files → Add admin folder → Create desktop icon
4. Restart computer
5. Launch PyCharm



### Step 3: Create a Virtual Environment in PyCharm

**Why Virtual Environments?**
- Isolates project dependencies
- Prevents conflicts between different projects
- Each project has its own Python version and packages

**Steps:**
1. File → New Project
2. Specify base interpreter (Python version)
3. Name the project
4. Create
5. PyCharm automatically creates a virtual environment

**Testing Installation:**
```python
print("Hello World")
# Run the file - should execute without errors
```



### Step 4: Create Multiple Virtual Environments (Optional)

**For Testing Different Python Versions:**
1. File → Settings → Project → Python Interpreter
2. Click "Show All"
3. Click "Add" → Select different Python version
4. Name the environment (e.g., "python_3_7")
5. Click OK

**Switching Between Environments:**
- Click the Python version button at bottom of PyCharm
- Select desired environment from the dropdown
- Libraries are isolated per environment

---





## Chapter 4.1 - Package Installations

### Using requirements.txt

**What is requirements.txt?**
- Text file listing all project dependencies and their versions
- Standard way to manage Python dependencies

**How to Use:**
1. Download requirements.txt from the course website (computer vision.zone)
2. Copy file to your project directory
3. In PyCharm: Find the file in project explorer
4. Right-click → Install requirements
5. PyCharm will install all dependencies listed in the file

**Example requirements.txt Content:**
```
opencv-python==4.6.0
ultralytics==8.x.x
cvzone==1.5.6
numpy>=1.20.0
scikit-image>=0.19.0
```

**Version Specification Symbols:**
- `==`: Exact version (use this version only, no alternatives)
  - Example: `opencv-python==4.6.0`
- `>=`: Minimum version or newer
  - Example: `numpy>=1.20.0` (use 1.20.0 or any newer version)

**Manual Package Installation:**
1. File → Settings → Project [Name] → Python Interpreter
2. Click "+" to add package
3. Search for package name
4. Select version (latest or specific)
5. Click "Install Package"

**Why Some Packages are Pinned to Exact Versions:**
- Some packages have bugs in newer versions
- Example: OpenCV 4.6.8+ has auto-connection issues, so we use 4.6.0
- If newer versions work for you, feel free to use them
- If you encounter issues, downgrade/upgrade to compatible version

---





## Chapter 5 - Running YOLO

### Basic YOLO Detection Setup

**Code Structure:**
```python
from ultralytics import YOLO
import cv2

# Create model instance
model = YOLO("yolov8n.pt")  # n=nano, m=medium, l=large

# Run inference
results = model.predict(source="image.png", show=True)

# Keep window open
cv2.waitKey(0)
```



### YOLO Model Sizes

| Size | Speed | Accuracy | Use Case |
|------|-------|----------|----------|
| **Nano (n)** | Fastest | Lower | Fast real-time detection, low resources |
| **Small (s)** | Medium | Medium | Balanced |
| **Medium (m)** | Slower | Better | More accuracy needed |
| **Large (l)** | Slowest | Highest | Maximum accuracy required |

**Key Observations:**
- Nano: ~6 MB file size, fastest inference
- Large: ~83 MB file size, much slower but more accurate
- Nano misses some objects that Large detects
- For most applications, Nano or Medium is sufficient



### Organizing Weights

**Create a Central Weights Directory:**
1. Create folder in main project: `yolo_weights`
2. Specify path in code: `../yolo_weights/yolov8n.pt`
3. Benefits:
   - Don't download same weights for each chapter/project
   - Saves disk space and time
   - Easier to manage model versions



### Running on Different Images

**Syntax:**
```python
results = model.predict(source="Images/image_number.png", show=True)
```

**Key Insights:**
- Confidence levels vary: Closer objects detected with higher confidence
- Quality of image matters: Blurry/distant objects have lower confidence
- Can switch between model sizes to see different detection results

---





## Chapter 6 - YOLO with Webcam

### Webcam Setup with OpenCV

**Code Structure:**
```python
import cv2
from ultralytics import YOLO
import cvzone

# Initialize webcam
cap = cv2.VideoCapture(1)  # 0=default, 1=if multiple cameras

# Set resolution
cap.set(3, 1280)  # Width (Property ID 3)
cap.set(4, 720)   # Height (Property ID 4)

# Create model
model = YOLO("yolov8n.pt")

# Main loop
while True:
    success, img = cap.read()
    
    # Run detection with streaming
    results = model(img, stream=True)
    
    cv2.imshow("YOLO Webcam", img)
    cv2.waitKey(1)  # 1ms delay
```

**Common Resolutions:**
- 640 x 480 (common webcam resolution)
- 1280 x 720 (HD)
- 1920 x 1080 (Full HD)



### Extract Bounding Box Information

**Getting Detection Details:**
```python
for r in results:
    boxes = r.boxes
    for box in boxes:
        # Get bounding box coordinates
        x1, y1, x2, y2 = box.xyxy[0]
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        
        # Get confidence
        conf = box.conf[0]
        
        # Get class ID and name
        cls = int(box.cls[0])
        class_name = class_names[cls]
```



### Drawing Rectangles Manually

**Using OpenCV:**
```python
cv2.rectangle(img, (x1, y1), (x2, y2), (B, G, R), thickness)
```

**Using CVZone (Fancy Rectangles):**
```python
cvzone.cornerRect(img, (x1, y1, width, height), l=15)
```

**Color Format (BGR):**
- (0, 0, 255) = Red
- (0, 255, 0) = Green
- (255, 0, 0) = Blue



### Displaying Class Names and Confidence

**Using CVZone putTextRect:**
```python
cvzone.putTextRect(
    img, 
    f"{class_name} {conf:.2f}", 
    (x1, y1 - 20),
    scale=0.7,
    thickness=1,
    offset=5
)
```

**Features:**
- Automatically centers text in rectangle
- Adjustable scale and thickness
- Offset parameter for positioning



### Filter by Class

**Only Detect Specific Objects:**
```python
if class_name in ["car", "truck", "bus", "motorbike"]:
    # Draw and process detection
    ...
else:
    # Skip this detection
    continue
```



### Testing on Videos

```python
cap = cv2.VideoCapture("videos/cars.mp4")
# Rest of code remains the same
```

---





## Chapter 7 - YOLO with GPU

### Why use GPU?

**Performance Comparison (on Large model):**
- CPU: ~300ms per inference → 3 FPS (Very slow)
- GPU: ~10ms per inference → 100 FPS (30X faster!)



### GPU Requirements

**Check GPU Compatibility:**
1. NVIDIA graphics card required (AMD GPUs partially supported)
2. Visit NVIDIA website to verify compute capability
3. More powerful GPU = Better performance



### Installation Steps

#### Step 1: Install Visual Studio
- Required by CUDA toolkit
- Download Community Edition from Visual Studio website
- **Important**: Install "Development with C++" workload
- This step takes significant time

#### Step 2: Install NVIDIA Graphics Driver
1. Go to NVIDIA driver downloads website
2. Select:
   - GeForce (if using consumer GPU)
   - Your GPU model (e.g., RTX 3080 Ti)
   - Windows version and 64-bit
3. Download and run installer
4. Simple wizard installation process

#### Step 3: Install CUDA Toolkit
1. Go to NVIDIA CUDA downloads
2. Select:
   - Windows
   - x86_64
   - Version 11.x (match your needs)
   - Local installer
3. Run installer
4. Files install to `Program Files/NVIDIA GPU Computing Toolkit/CUDA/[version]`

#### Step 4: Install CUDA Deep Neural Network (cuDNN)
1. Register/Login on NVIDIA website (free)
2. Download cuDNN matching CUDA version
3. Extract files
4. Copy files to CUDA installation directory:
   - `bin/` files → `CUDA_PATH/bin/`
   - `include/` files → `CUDA_PATH/include/`
   - `lib/x64/` files → `CUDA_PATH/lib/x64/`

#### Step 5: Set Environment Variables
1. Edit system environment variables
2. Verify/Add `CUDA_PATH` → Points to CUDA installation
3. Ensure PATH includes CUDA bin folder

#### Step 6: Install PyTorch with CUDA Support
1. Go to pytorch.org
2. Select:
   - PyTorch stable version
   - pip
   - Python
   - CUDA (your version, e.g., 11.6)
3. Copy command and run in PyCharm terminal
   - **Important**: Use terminal at **project level** (not Local)
   - Running at Local installs globally
   - Running at project level installs in virtual environment



### Verify GPU Installation

```python
import torch
print(torch.cuda.is_available())  # Should be True
print(torch.cuda.get_device_name(0))  # Shows GPU name
```



### In YOLO Code

```python
# GPU is automatically used if CUDA is properly installed
results = model.predict(source=..., show=True)
# Output will show "CUDA:0" and GPU model name if working correctly
```



### Troubleshooting GPU Issues

**If GPU not detected:**
1. Verify all installation steps completed
2. Check matching versions of CUDA and PyTorch
3. Restart PyCharm after installing PyTorch
4. Uninstall and reinstall PyTorch with correct CUDA version

---





## Premium Courses

The course recommends several advanced CV.Zone courses:

### 1. Computer Vision Web Development
- Learn web development basics
- Integrate computer vision with web applications
- Projects: Customer engagement, car counting, face attendance, shirt size measurement



### 2. Advanced Zone Programming

- Drone programming fundamentals
- Advanced concepts: Face following, body following, gesture control



### 3. Computer Vision Mobile Apps

- Create apps for iOS and Android
- Projects: Object detection, AR, face detection, document scanner
- Single app works on both platforms



### 4. Computer Vision Arduino

- Hardware and software integration
- Projects: Conveyor belt assembly, face tracking, gesture control, smart door lock



### 5. Computer Vision Game Development

- Create games using CV techniques
- Projects: Fruit Ninja, Balloon Pop, Squid Game, Cookie Cutter



### 6. Computer Vision with Jetson Nano

- Embedded device programming
- Projects: Lane following robot, eye tracking, object following

---





## Project 1 - Car Counter

### Objective
Count the number of cars passing through a specific region in a video using object detection and tracking.



### Key Concepts

#### 1. Define Detection Region (Mask)
**Problem:** Don't want to detect cars outside the main area (e.g., in parking lot)

**Solution: Create a Mask**
1. Use Canva.com with video dimensions (e.g., 1280 x 720)
2. Import video as background
3. Draw rectangles for regions to detect
4. Make unwanted regions black
5. Export as PNG image
6. Overlay mask on video using OpenCV

**Code:**
```python
mask = cv2.imread("mask.png")
region = cv2.bitwise_and(img, mask)
```



#### 2. Object Tracking (SORT Algorithm)

**Problem:** Frame-to-frame detection doesn't know if same car is repeated

**Solution:** Assign unique IDs to tracked objects

**Implementation:**
```python
from sort import Sort

tracker = Sort(max_age=20, min_hits=2, iou_threshold=0.3)

# In each frame
detections = np.array([...])  # Format: [x1, y1, x2, y2, confidence]
tracked_results = tracker.update(detections)

for result in tracked_results:
    x1, y1, x2, y2, id = result
    # Draw with ID
```

**Parameters:**
- `max_age`: Frames to wait before losing track
- `min_hits`: Minimum detections to confirm object
- `iou_threshold`: IoU threshold for matching



#### 3. Filter by Class

```python
current_class = class_names[int(cls)]
if current_class == "car" and confidence > 0.3:
    # Add to detections
```



#### 4. Create Detection Line

```python
# Define line coordinates
line = [x_start, y_start, x_end, y_end]

# Draw line
cv2.line(img, (line[0], line[1]), (line[2], line[3]), (0, 0, 255), 5)
```



#### 5. Count Crossings

**Find Center of Bounding Box:**
```python
cx = (x1 + x2) // 2
cy = (y1 + y2) // 2
```

**Check if Center Crosses Line:**
```python
# Define threshold region around line (e.g., ±15 pixels)
if line[1] - 15 < cy < line[1] + 15 and line[0] < cx < line[2]:
    if id not in counted_ids:
        counted_ids.append(id)
        total_count += 1
```

**Use Set to Prevent Double Counting:**
```python
counted_ids = set()  # Store IDs already counted
```



### Complete Workflow

1. Capture video frame
2. Apply mask to get region of interest
3. Run YOLO detection with streaming
4. Extract bounding boxes and filter by class
5. Send detections to SORT tracker
6. Check if tracked object crosses counting line
7. Add ID to counted set if new crossing
8. Display count on screen

---





## Project 2 - People Counter

### Objective
Count people moving in different directions (e.g., up and down on an escalator).



### Key Differences from Car Counter

- Multiple counting lines for different directions
- Separate counters for each direction
- Modified mask for escalator region



### Implementation Details

#### Multiple Counting Lines

```python
# Up and down lines
limits_up = [x_start, y_start, x_end, y_stop]
limits_down = [x_start2, y_start2, x_end2, y_stop2]

# Draw both lines
cv2.line(img, (limits_up[0], limits_up[1]), (limits_up[2], limits_up[3]), (0, 255, 0), 5)
cv2.line(img, (limits_down[0], limits_down[1]), (limits_down[2], limits_down[3]), (0, 0, 255), 5)
```



#### Separate Counters

```python
total_count_up = []
total_count_down = []

# Check crossing direction
if limits_up[1] - 15 < cy < limits_up[1] + 15:
    if id not in total_count_up:
        total_count_up.append(id)

if limits_down[1] - 15 < cy < limits_down[1] + 15:
    if id not in total_count_down:
        total_count_down.append(id)
```



#### Display Both Counts

```python
# Color coding: Green for up, Red for down
cv2.putText(img, f"Up: {len(total_count_up)}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 5, (0, 255, 0), 8)
cv2.putText(img, f"Down: {len(total_count_down)}", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 5, (0, 0, 255), 8)
```



### Graphics Overlay

- Download/create graphics.png with design
- Overlay on video using CVZone
- Update graphics positioning based on frame dimensions

---





## Project 3 - PPE Detection (Custom Training)

### Objective
Train a custom YOLO model to detect Personal Protective Equipment (PPE): Hard hats, safety vests, masks.



### Custom Dataset Preparation

#### Dataset Format
**Required Structure:**
```
dataset/
├── train/
│   ├── images/
│   └── labels/
├── val/
│   ├── images/
│   └── labels/
├── test/
│   ├── images/
│   └── labels/
└── data.yaml
```



#### Label Format (YOLO Format)

Text file for each image:
```
<class_id> <x_center> <y_center> <width> <height>
<class_id> <x_center> <y_center> <width> <height>
...
```

- Coordinates are **normalized** (0 to 1)
- Multiple objects per image supported



#### data.yaml File

```yaml
path: /path/to/dataset
train: images/train
val: images/val
test: images/test

nc: 10  # number of classes
names:
  0: hard_hat
  1: no_hard_hat
  2: mask
  3: no_mask
  4: safety_vest
  ...
```



### Labeling Images

**Tool:** LabelImg (Available on GitHub)

**Steps:**
1. Download LabelImg and extract
2. Run labelImg.exe
3. Set predefined classes (e.g., hard_hat, mask, safety_vest)
4. Open directory with images
5. Press 'W' to create bounding box
6. Select class and save
7. Export in YOLO format



### Training on Google Colab

**Advantages:**
- Free GPU access (Tesla T4)
- Upload dataset to Google Drive
- No local hardware requirements

**Steps:**

1. **Mount Google Drive:**
```python
# In Google Colab
! pip install ultralytics
from google.colab import drive
drive.mount('/content/drive')
```

2. **Prepare data.yaml with correct paths:**
```yaml
path: /content/drive/My Drive/datasets/construction_safety
train: train
val: val
test: test
```

3. **Train Model:**
```python
from ultralytics import YOLO

model = YOLO('yolov8l.pt')
results = model.train(
    data='/content/drive/My Drive/datasets/construction_safety/data.yaml',
    epochs=50,
    imgsz=640
)
```

4. **Download Best Weights:**
- Files saved in `runs/detect/train/`
- Download `best.pt`



### Using Trained Model

```python
model = YOLO("ppe.pt")  # Load trained model
results = model.predict(source="video.mp4", stream=True)
```



### Filtering by Class

```python
class_names = {0: 'hard_hat', 1: 'no_hard_hat', 2: 'mask', ...}

for r in results:
    for box in r.boxes:
        cls_id = int(box.cls[0])
        class_name = class_names[cls_id]
        conf = box.conf[0]
        
        if class_name in ["hard_hat", "mask", "safety_vest"] and conf > 0.5:
            # Green = has PPE
            color = (0, 255, 0)
        else:
            # Red = missing PPE
            color = (0, 0, 255)
        
        # Draw with color
```



### Results Display

- Different colors for compliance/non-compliance
- Scale text appropriately: `scale=1` for visibility
- Adjust thickness: `thickness=1-3` for large overlays

---





## Project 4 - Poker Hand Detector

### Objective
Create a system that:
1. Detects playing cards from image/video
2. Identifies each card (rank and suit)
3. Classifies the poker hand (pair, two pair, three of a kind, etc.)



### Phase 1: Card Detection (YOLO)

#### Dataset
- Available on Roboflow Universe: "Playing Cards dataset"
- 52 classes (one for each card in a deck)
- Classes named: "AH" (Ace of Hearts), "2D" (Two of Diamonds), etc.



#### Training

```python
model = YOLO('yolov8l.pt')
results = model.train(
    data='/path/to/playing_cards/data.yaml',
    epochs=50
)
```



#### Implementation

```python
model = YOLO("playing_cards.pt")

hand = []
for r in results:
    for box in r.boxes:
        class_name = class_names[int(box.cls[0])]
        if len(hand) < 5:  # Need 5 cards for poker hand
            hand.append(class_name)
```



### Phase 2: Poker Hand Classification

#### Card Parsing
Extract rank and suit from card string:
```python
def parse_card(card):
    if len(card) == 2:
        rank = card[0]
        suit = card[1]
    elif len(card) == 3:
        rank = card[0:2]  # "10"
        suit = card[2]
    return rank, suit
```



#### Convert Ranks to Numbers

```python
rank_values = {
    'A': 14, 'K': 13, 'Q': 12, 'J': 11,
    '10': 10, '9': 9, '8': 8, '7': 7,
    '6': 6, '5': 5, '4': 4, '3': 3, '2': 2
}
```



#### Check for Flush (All Same Suit)

```python
def is_flush(hand):
    suits = [card[1] for card in hand]
    return len(set(suits)) == 1
```



#### Check for Straight (Consecutive Ranks)

```python
def is_straight(hand):
    sorted_ranks = sorted(hand)
    # Check if each rank is previous + 1
    return all(sorted_ranks[i] == sorted_ranks[i-1] + 1 
               for i in range(1, len(sorted_ranks)))
```



#### Check Unique Ranks

```python
def analyze_ranks(hand):
    unique_ranks = set(hand)
    rank_counts = {rank: hand.count(rank) for rank in unique_ranks}
    return rank_counts
```

#### Poker Hand Rankings (Highest to Lowest)

| Rank | Hand | Examples | Unique Count | Condition |
|------|------|----------|--------------|-----------|
| 10 | Royal Flush | AKQJTall same suit | 5 | Flush + Straight A-K-Q-J-10 |
| 9 | Straight Flush | 9-8-7-6-5all same suit | 5 | Flush + Straight |
| 8 | Four of a Kind | AAAA + K | 2 | One rank appears 4 times |
| 7 | Full House | AAA + KK | 2 | 3 of one rank + 2 of another |
| 6 | Flush | 5 cards same suit | 5 | All same suit |
| 5 | Straight | 9-8-7-6-5 | 5 | Consecutive ranks |
| 4 | Three of a Kind | AAA + K + Q | 3 | One rank appears 3 times |
| 3 | Two Pair | AA + KK + Q | 3 | Two ranks appear 2 times each |
| 2 | Pair | AA + K + Q + J | 4 | One rank appears 2 times |
| 1 | High Card | A + K + Q + J + 9 | 5 | No pattern |



#### Implementation Algorithm

```python
def find_poker_hand(hand):
    ranks, suits = parse_cards(hand)
    sorted_ranks = sorted(ranks, key=lambda x: rank_values[x], reverse=True)
    unique_ranks = set(ranks)
    
    possible_hands = []
    
    # Check flush
    if is_flush(hand):
        if is_royal(sorted_ranks):
            return "Royal Flush"  # 10
        elif is_straight(sorted_ranks):
            return "Straight Flush"  # 9
        else:
            possible_hands.append(6)  # Flush
    
    # Check straight
    if is_straight(sorted_ranks):
        possible_hands.append(5)  # Straight
    
    # Check unique counts
    unique_count = len(unique_ranks)
    
    if unique_count == 2:
        # Either Four of a Kind or Full House
        for rank, count in rank_counts.items():
            if count == 4:
                possible_hands.append(8)  # Four of a Kind
            elif count == 3:
                possible_hands.append(7)  # Full House
    
    elif unique_count == 3:
        # Either Three of a Kind or Two Pair
        for rank, count in rank_counts.items():
            if count == 3:
                possible_hands.append(4)  # Three of a Kind
            elif count == 2:
                possible_hands.append(3)  # Two Pair
    
    elif unique_count == 4:
        possible_hands.append(2)  # Pair
    
    else:
        possible_hands.append(1)  # High Card
    
    # Return highest ranking hand
    return hand_names[max(possible_hands)]
```



### Phase 3: Integration

```python
from poker_hand_detector_function import find_poker_hand

hand = []
for r in results:
    for box in r.boxes:
        class_name = class_names[int(box.cls[0])]
        hand.append(class_name)

if len(hand) == 5:
    hand = list(set(hand))  # Remove duplicates
    poker_hand = find_poker_hand(hand)
    
    # Display result
    cv2.putText(img, f"Your hand: {poker_hand}", (0, 75),
                cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 255, 0), 6)
```



### Testing Results

Expected to correctly identify:
- Royal Flush: A-K-Q-J-10 all same suit
- Straight Flush: Any 5 consecutive ranks, same suit
- Four of a Kind: Any 4 matching ranks
- Full House: 3 matching + 2 matching different rank
- Flush: Any 5 cards same suit
- Straight: Any 5 consecutive ranks
- Three of a Kind: 3 matching ranks
- Two Pair: 2 matching + 2 different matching
- Pair: 2 matching ranks
- High Card: No pattern

---





## Key Takeaways

1. **Object Detection is Powerful**: Can solve real-world problems in a weekend
2. **YOLO is Efficient**: Single-pass detection enables real-time performance
3. **GPU Matters**: 30X speedup with proper GPU installation
4. **Tracking Enables Counting**: Assign IDs to track objects across frames
5. **Custom Models are Feasible**: Google Colab makes training accessible
6. **Integration is Key**: Combine detection, tracking, and logic for useful applications
7. **Metrics Matter**: IoU, Precision, Recall, and mAP help evaluate model performance

---





## Additional Resources

- **Course Website**: computer vision.zone
- **Free Downloads**: All course materials, images, videos, weights
- **YOLO**: ultralytics.com
- **Playing Cards Dataset**: Roboflow Universe
- **PPE Dataset**: Roboflow Universe
- **LabelImg**: GitHub (for custom dataset labeling)
- **PyTorch**: pytorch.org (for GPU support)
- **Colab**: colab.research.google.com (free GPU training)






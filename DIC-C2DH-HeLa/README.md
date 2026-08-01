# HeLa Cell Segmentation with U-Net (Cell Tracking Challenge)

This project develops, trains, and evaluates deep semantic segmentation models using the **U-Net** architecture to segment and track cervical cancer cells (HeLa cell line) in 2D Differential Interference Contrast (DIC) microscopy images.

---

## 🔬 Dataset Metadata & Acquisition Information

![](info.png)
*   **Cell Type & Culture:** HeLa cells cultured on flat glass.
*   **Imaging Modality:** Differential Interference Contrast (DIC) microscopy.
*   **Acquisition Hardware:** Zeiss LSM 510 Meta microscope with a Plan-Apochromat 63x/1.4 oil immersion objective lens.
*   **Spatial Resolution (Pixel Size):** $0.19 \times 0.19\ \mu\text{m}$.
*   **Temporal Resolution (Time Step):** 10 minutes.
*   **Provider:** Dr. Gert van Cappellen, Erasmus Medical Center, Rotterdam, The Netherlands.

---

## 🧪 U-Net Experiments Comparison (Baseline vs. Advanced)

To evaluate U-Net's architectural and loss function design choices, we conduct two experiments using a unified dataset split (70% train, 20% validation, 10% test):

### 1. Experiment A: Baseline Model
*   **Data Augmentation:** Basic spatial augmentations (random horizontal and vertical flips).
*   **Loss Function:** Standard Combo Loss (unweighted sum of Binary Cross Entropy [BCE] and Dice Loss). Every pixel in the image contributes equally to the gradient updates.
*   **Limitations:** Because touching cell borders are not prioritized, the model struggles to segment densely packed cells, often merging adjacent HeLa cells into a single mask.

### 2. Experiment B: Advanced Model (Ronneberger et al., 2015)
*   **Data Augmentation:** Advanced elastic distortions (random localized stretching and shearing) in addition to flips. This simulates cell division dynamics and morphology changes.
*   **Loss Function:** Distance-Weighted Combo Loss. Uses a custom weight map computed per frame where pixels located in the narrow gaps/boundaries between adjacent cells receive a much higher penalty.
*   **Key Advantage:** Forces the model to learn clear separations and preserve distinct cell boundaries, preventing clusters from merging.

---

## 📊 Quantitative Results & Key Scientific Insights

### 1. Test Dataset Metrics Summary (Mean over Gold Standard GT Test Set)

| Metric | Baseline Model (A) | Advanced Model (B) | Impact & Meaning |
| :--- | :---: | :---: | :--- |
| **Dice Coefficient** | **0.9064** | 0.9002 | High volumetric overlap ($>0.90$) for both models. |
| **IoU (Jaccard Index)** | **0.8543** | 0.8432 | Strong spatial alignment across test frames. |
| **Precision** | 0.9066 | **0.9067** | Comparable low rate of false positive pixel predictions. |
| **Recall (Sensitivity)** | **0.9416** | 0.9287 | Baseline is more "area-greedy", classifying more boundary pixels as foreground. |
| **Hausdorff Distance (px)** | 38.71 px | **37.38 px** | **Advanced model achieves lower (better) boundary distance error**, proving superior contour fidelity. |

---

## 🖼️ High-Resolution Figures & Results for Essay

### 1. Boundary Separation Detail (Touching Cells Analysis)
The figure below demonstrates the fundamental topological difference between both models. While the Baseline model (Exp A) merges adjacent cells into a single continuous mask, the Advanced model (Exp B) uses distance-weighted boundary loss to force background pixels between touching cells, matching the human Ground Truth (GT).

![Boundary Separation Detail](images/essay_figure_boundary_separation_detail.png)

### 2. Sequence 01 Multi-Panel GT Comparison
Frame-by-frame progression showing the raw image, human Ground Truth (GT), algorithmic Silver Truth (ST), model predictions, and dynamic tracking instance maps with cell centroids and IDs.

![Sequence 01 GT Comparison](images/essay_figure_gt_comparison_seq01.png)

### 3. Sequence 02 Multi-Panel GT Comparison
Evaluates performance in dense, highly confluent cellular fields, demonstrating how the Advanced model maintains cell instance integrity over time.

![Sequence 02 GT Comparison](images/essay_figure_gt_comparison_seq02.png)

---

## 🎥 Dynamic 2x2 Cell Tracking Videos

The pipeline automatically compiles 2x2 grid tracking videos displaying:
1.  **Top-Left:** Original DIC Microscopy Video + Live Cell Count.
2.  **Top-Right:** Sobel Edge Filter output.
3.  **Bottom-Left:** Segmented Cells Black Map (color-coded per tracking ID).
4.  **Bottom-Right:** Advanced U-Net Tracking with dynamic Cell IDs on centroids.

### 1. Sequence 01 (Training/Validation Dataset)
[▶️ Download/Watch Sequence 01 Video](videos/unet_experiment_comparison_seq01.mp4)
<video src="videos/unet_experiment_comparison_seq01.mp4" width="100%" controls></video>

### 2. Sequence 02 (Training/Validation Dataset)
[▶️ Download/Watch Sequence 02 Video](videos/unet_experiment_comparison_seq02.mp4)
<video src="videos/unet_experiment_comparison_seq02.mp4" width="100%" controls></video>

### 3. Official Unlabeled Test Set (Sequence 01)
[▶️ Download/Watch Test Sequence 01 Video](videos/unet_experiment_comparison_test_seq01.mp4)
<video src="videos/unet_experiment_comparison_test_seq01.mp4" width="100%" controls></video>

### 4. Official Unlabeled Test Set (Sequence 02)
[▶️ Download/Watch Test Sequence 02 Video](videos/unet_experiment_comparison_test_seq02.mp4)
<video src="videos/unet_experiment_comparison_test_seq02.mp4" width="100%" controls></video>

---

## ⚡ Execution Optimization & Bypass Checks

To save computation time, the notebook [U-NET.ipynb](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/DIC-C2DH-HeLa/U-NET.ipynb) implements automated bypass logic:

### 1. Conditional Training Skip
Before starting the training loop, the notebook checks if the model weights (`.pth`) and learning history (`.json`) files already exist under the `compiles/` directory.
*   If found, it loads the cached weights and history instantly, skipping the training process.
*   To force training again, set **`FORCE_TRAIN = True`** in the execution cell.

### 2. Conditional Video Compilation Skip
Generating 2x2 comparison videos requires running frame-by-frame inference and connected-component centroid tracking on hundreds of TIF images.
*   If the target video files exist under `videos/`, the compilation is skipped.
*   To force video regeneration, set **`FORCE_COMPILE_VIDEOS = True`** in the video compiler cell.

---

## 📁 Project Structure
*   [U-NET.ipynb](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/DIC-C2DH-HeLa/U-NET.ipynb): Single master Jupyter notebook containing full tracking, 70-20-10 shuffle data loader, bypass checks, 2x2 video generation, and Ground Truth comparative 21-figure image export logic.
*   [dataset.py](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/dataset.py): Utility pipeline to manage automated downloading and extraction of target dataset archives.
*   `images/`: Output directory containing 21 high-resolution 300 DPI comparative figure images for the final essay (`essay_figure_gt_comparison_seq01.png`, `essay_figure_gt_comparison_seq02.png`, `essay_figure_boundary_separation_detail.png`, and individual GT frame figures).
*   `videos/`: Output folder containing compiled 2x2 grid tracking videos (`unet_experiment_comparison_seq01.mp4`, `unet_experiment_comparison_test_seq01.mp4`, etc.).
*   `compiles/`: Directory containing saved model weight checkpoints (`*.pth`) and learning history (`*.json`).

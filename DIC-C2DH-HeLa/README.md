# HeLa Cell Segmentation with U-Net (Cell Tracking Challenge)

This project develops, trains, and evaluates deep semantic segmentation models using the **U-Net** architecture to segment cervical cancer cells (HeLa cell line) in 2D Differential Interference Contrast (DIC) microscopy.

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

## ⚙️ Testing and Validation Strategy

### The Test Dataset Constraint
In the official **Cell Tracking Challenge**, the test dataset (e.g., `data/test/01` and `data/test/02`) **does not include ground truth labels or segmentation masks**. These labels are kept secret by the challenge organizers to evaluate submissions objectively and prevent overfitting or cheating. Consequently, it is **impossible to compute quantitative validation metrics** (such as the Dice Coefficient or IoU) directly on the official test set.

### Our Solution
To overcome this constraint, we partition the fully annotated **Training Dataset** (which includes two complete sequences, `01` and `02`, with both manual Ground Truth `GT` and algorithmic Silver Truth `ST` masks):
1.  **Training Partition:** Sequence `01` is used to train and optimize the weights of the network (pre-training on ST, followed by fine-tuning on GT).
2.  **Validation & Test Partition:** Sequence `02` is kept entirely separate during training. We use it as our local test partition to:
    *   Compute quantitative curves (Validation Loss, Dice, and IoU).
    *   Generate qualitative visualizations and compile the 2x2 comparison videos.
3.  **Generalization Test:** We support running inference on any external `.mp4` file placed at `DIC-C2DH-HeLa/videos/video.mp4` to examine out-of-distribution performance.

---

## 🧪 U-Net Experiments Comparison (Baseline vs. Advanced)

To evaluate U-Net's design choices, we conduct two experiments using a unified dataset split (70% train, 20% validation, 10% test):

### 1. Experiment A: Baseline Model
*   **Data Augmentation:** Basic spatial augmentations (random horizontal and vertical flips).
*   **Loss Function:** Standard Combo Loss (unweighted sum of Binary Cross Entropy [BCE] and Dice Loss). Every pixel in the image contributes equally to the gradient updates.
*   **Limitations:** Because touching cell borders are not prioritized, the model struggles to segment densely packed cells, often merging adjacent HeLa cells into a single mask.

### 2. Experiment B: Advanced Model (Ronneberger et al., 2015)
*   **Data Augmentation:** Advanced elastic distortions (random localized stretching and shearing) in addition to flips. This simulates cell division dynamics and morphology changes.
*   **Loss Function:** Distance-Weighted Combo Loss. Uses a custom weight map computed per frame where pixels located in the narrow gaps/boundaries between adjacent cells receive a much higher penalty.
*   **Key Advantage:** Forces the model to learn clear separations and preserve distinct cell boundaries, preventing clusters from merging.

---

## ⚡ Execution Optimization & Bypass Checks

To save computation time, the notebook [U-Net_tracking.ipynb](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/DIC-C2DH-HeLa/U-Net_tracking.ipynb) implements automated bypass logic:

### 1. Conditional Training Skip
Before starting the training loop, the notebook checks if the model weights (`.pth`) and learning history (`.json`) files already exist under the `compiles/` directory.
*   If found, it loads the cached weights and history instantly, skipping the training process.
*   To force training again, set **`FORCE_TRAIN = True`** in the execution cell.

### 2. Conditional Video Compilation Skip
Generating 2x2 comparison videos requires running frame-by-frame inference and connected-component centroid tracking on hundreds of TIF images.
*   If the target video files exist under `videos/`, the compilation is skipped.
*   To force video regeneration, set **`FORCE_COMPILE_VIDEOS = True`** in the video compiler cell.

---

## 📈 How to Verify if the Algorithm is Working

We verify the algorithm's performance on three distinct levels:

### 1. Quantitative Verification (Numeric Metrics)
*   **Loss Convergence:** Both training and validation loss curves (Combo Loss) must steadily decrease over the epochs. A plateau or an increase in validation loss while training loss continues to drop indicates overfitting.
*   **Segmentation Thresholds (Dice & IoU):**
    *   **Dice $< 0.70$:** Poor performance. The model is failing to outline cell bodies accurately.
    *   **Dice $0.70 - 0.85$:** Moderate performance. Basic localization is correct, but boundaries are noisy or miss small details.
    *   **Dice $> 0.85$:** High performance. Precise edge alignment, suitable for biological tracking.

### 2. Qualitative Verification (Visual Inspection)
*   **Static Frame Predictions:** Compare the raw frame, target mask, and predicted mask side-by-side. Look for:
    *   **False Positives:** Small segmented spots in background areas with no cells.
    *   **False Negatives:** Cells that are visible to the human eye but completely ignored by the model.
*   **Cell Separation (Boundary Precision):** Pay close attention to areas where cells are clustered together. 
    *   **Baseline (Exp A):** Often merges touching cells into a single mask.
    *   **Advanced (Exp B):** Uses the paper's distance-weighted loss function to force a thin separating boundary of background pixels between touching cells.

### 3. Dynamic Verification (Video Consistency)
*   **Temporal Stability:** Play the compiled video grid in `videos/unet_experiment_comparison.mp4`. The segmentation overlays should remain stable. Frequent flickering or masks blinking on and off indicate lack of temporal consistency.
*   **Mitosis Detection:** Observe cells undergoing division. A well-performing model will adapt the mask shape during elongation and split it cleanly into two separate masks at the exact moment of division.
*   **Sobel Alignment:** The Sobel edge filter quadrant (top-right) acts as a physical boundary reference. The boundaries of your segmentations in the bottom quadrants should align with the highlighted Sobel gradient lines.

---

## 📁 Project Structure
*   [U-Net_tracking.ipynb](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/DIC-C2DH-HeLa/U-Net_tracking.ipynb): Primary notebook containing full tracking, 70-20-10 shuffle data loader, bypass checks, and figure export logic.
*   [U-NET.ipynb](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/DIC-C2DH-HeLa/U-NET.ipynb): Educational Jupyter notebook with detailed step-by-step U-Net explanations.
*   [dataset.py](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/dataset.py): Utility pipeline to manage automated downloading and extraction of target dataset archives.
*   `images/`: Output directory containing high-resolution 300 DPI comparative figure figures for the final essay (`essay_figure_gt_comparison_seq01.png`, `essay_figure_gt_comparison_seq02.png`, `essay_figure_boundary_separation_detail.png`, etc.).
*   `videos/`: Output folder containing compiled 2x2 grid tracking videos (`unet_experiment_comparison_seq01.mp4`, `unet_experiment_comparison_test_seq01.mp4`, etc.).
*   `compiles/`: Directory containing saved model weight checkpoints (`*.pth`) and learning history (`*.json`).

# U-Net: Biomedical Image Segmentation & Cell Tracking

This repository contains the implementation of the U-Net architecture for biomedical image segmentation, developed during a research internship in South Korea. 

It features a complete, research-level pipeline for segmenting and tracking HeLa cervical cancer cells in 2D Differential Interference Contrast (DIC) microscopy images using PyTorch.

---

## 🚀 HeLa Cell Segmentation & Tracking Pipeline

This pipeline combines deep learning segmentation with centroid-based cell tracking and statistical significance analysis:

1. **Dataset Verification & Download**: Automates downloading the Zeiss DIC-HeLa dataset if not found locally.
2. **Interactive 4-Panel Visualizer**: Provides an interactive browser widget to view Raw, Ground Truth (GT), Silver Truth (ST), and Tracking (TRA) mask frames simultaneously.
3. **Data Augmentation & Distance Weight Map**:
   - **Elastic Deformations**: Random elastic transformations applied synchronously to images and masks.
   - **U-Net Weight Map**: Computes pixel-wise distance weight maps to penalize boundary pixels, forcing the network to separate touching cells.
4. **U-Net Architecture**: Symmetric encoder-decoder with skip connections and optional Batch Normalization.
5. **Distance-Weighted Loss**: Combines weighted BCE and Dice losses.
6. **Training & Validation Orchestrator**: Supports dataset splitting (70-20-10) and logs training curves, validation metrics, and epoch times.
7. **Precision-Recall Analysis**: Computes optimal binarization thresholds by maximizing the F1 score over the test set.
8. **Statistical Significance Test**: Evaluates Baseline vs. Advanced models using non-parametric Wilcoxon signed-rank and paired t-tests, calculating bootstrap 95% confidence intervals and rank-biserial effect sizes.
9. **Centroid-Based Tracking**: Post-processes segmentation masks using proximity-based tracking to assign unique IDs to cells and output dynamic gridded videos.

---

## 📊 Experimental Results

Two main configurations were tested on the **DIC-C2DH-HeLa** dataset:
- **Baseline (A)**: Standard U-Net model trained with Combo Loss ($\alpha=0.5$) and no elastic deformations or distance weight maps.
- **Advanced (B)**: Model trained with distance-weighted Combo Loss and elastic deformation augmentation.

### 1. Quantitative Summary (Test GT Set)

Evaluation metrics were computed image-by-image on the Gold Standard test set. The table below lists the mean values and their **95% Confidence Intervals (CI)** calculated via non-parametric bootstrap (2,000 iterations):

| Metric | Baseline (A) | Advanced (B) |
| :--- | :--- | :--- |
| **Dice** | 0.9064 [0.8268, 0.9489] | 0.9002 [0.8205, 0.9431] |
| **IoU (Jaccard)** | 0.8543 [0.7667, 0.9029] | 0.8432 [0.7554, 0.8924] |
| **Precision** | 0.9066 [0.8120, 0.9580] | 0.9067 [0.8105, 0.9597] |
| **Recall (Sensitivity)** | 0.9416 [0.9329, 0.9517] | 0.9287 [0.9187, 0.9398] |
| **Specificity** | 0.9223 [0.8579, 0.9611] | 0.9232 [0.8583, 0.9623] |
| **F1-Score** | 0.9064 [0.8268, 0.9489] | 0.9002 [0.8205, 0.9431] |
| **MCC** | 0.8553 [0.7762, 0.9020] | 0.8432 [0.7626, 0.8915] |
| **Hausdorff Distance (px)** | 38.71 [28.29, 51.41] | 37.38 [27.34, 50.04] |

### 2. Statistical Significance Analysis

A paired comparison was conducted image-by-image (paired Wilcoxon signed-rank and paired t-test) to evaluate the difference:

*   **Recall**: Advanced model recall decreased by $0.0129$ on average ($p < 0.001$, highly significant, rank-biserial effect $r = 0.88$).
*   **Dice / IoU / F1**: Baseline showed a small but statistically significant improvement ($p \approx 0.01$, effect $r \approx 0.59$).
*   **Precision & Specificity**: No statistically significant differences were observed.
*   **Hausdorff Distance**: The Advanced model reduced the boundary error from $38.71\text{ px}$ to $37.38\text{ px}$, showing better alignment with visual boundaries.

---

## 📈 Figures and Plots

### Learning Curves
Shows the train/validation loss, overlap metrics, and calculation time per epoch.
![Learning Curves](DIC-C2DH-HeLa/results/figures/learning_curves.png)

### Metric Distributions
Violin and box plots of Dice, IoU, and Hausdorff distance over the test images.
![Metric Distributions](DIC-C2DH-HeLa/results/figures/metric_distributions.png)

### Precision-Recall & Threshold Tuning
Tuning curves showing the optimal binarization threshold to maximize F1-score.
![PR Curve & Threshold](DIC-C2DH-HeLa/results/figures/pr_curve_threshold.png)

### Qualitative Comparison
Shows the best, median, and worst-case segmentations compared to Ground Truth.
![Qualitative Comparison](DIC-C2DH-HeLa/results/figures/qualitative_best_median_worst.png)

---

## 🎥 Segmentation and Tracking Videos

The pipeline automatically compiles a 2x2 comparison video showcasing:
1. **Top-Left**: Raw input frame + Live Cell Count.
2. **Top-Right**: Sobel Edge Filter output.
3. **Bottom-Left**: Segmented cells mask (color-coded map).
4. **Bottom-Right**: Advanced U-Net Tracking with assigned Cell IDs.

### 1. Training Sequence 01
[Download/Watch Sequence 01 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq01.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq01.mp4" width="700" controls></video>

### 2. Training Sequence 02
[Download/Watch Sequence 02 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq02.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq02.mp4" width="700" controls></video>

### 3. Test Sequence 01 (Official Unannotated Test Set)
[Download/Watch Test Sequence 01 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq01.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq01.mp4" width="700" controls></video>

### 4. Test Sequence 02 (Official Unannotated Test Set)
[Download/Watch Test Sequence 02 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq02.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq02.mp4" width="700" controls></video>

### 5. Ingestion of External MP4 Videos
The pipeline can segment and track cells on arbitrary external MP4 video files placed in the `videos/` folder. Here is the comparative segmentation of `video.mp4`:
[Download/Watch External Video Result](DIC-C2DH-HeLa/videos/video_segmented_comparison.mp4)
<video src="DIC-C2DH-HeLa/videos/video_segmented_comparison.mp4" width="700" controls></video>

---

## 🛠 Setup & Requirements

Ensure you have the required dependencies installed:
```bash
pip install torch torchvision numpy pandas opencv-python matplotlib pillow scipy
```

To run the pipeline and compile reports, execute the cells in the [U-NET.ipynb](file:///Users/jorgearguello/Documents/Reesarch/InternShipSouthKorea/U-NET/DIC-C2DH-HeLa/U-NET.ipynb) notebook.

## 📖 References
*   Paper: [U-Net: Convolutional Networks for Biomedical Image Segmentation](Paper/u-net-biomedical-analysis.pdf)

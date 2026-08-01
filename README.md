# U-Net: Biomedical Image Segmentation & Cell Tracking

This repository contains a full, research-grade implementation of the **U-Net** architecture for biomedical image segmentation and cell tracking, developed during a research internship in South Korea. 

It provides an end-to-end pipeline to segment and track cervical cancer cells (HeLa cell line) in 2D Differential Interference Contrast (DIC) microscopy images (`DIC-C2DH-HeLa` dataset) using PyTorch.

---

## 🚀 Key Pipeline Features

1. **Automated Data Downloader**: Downloads and verifies dataset archives (`DIC-C2DH-HeLa`).
2. **Interactive 4-Panel Visualizer**: Browser widget displaying Raw Image, Ground Truth (GT), Silver Truth (ST), and Cell Tracking (`TRA`) with live cell counts.
3. **Data Augmentation & Distance Weight Map**:
   - **Elastic Deformations**: Gaussian-smoothed random displacements applied synchronously to images and masks.
   - **U-Net Distance Weight Map**: Computes pixel-wise distance weight maps penalizing narrow borders to separate touching cells.
4. **Modular U-Net Architecture**: Padded convolutions with BatchNorm and skip connections.
5. **Distance-Weighted Combo Loss**: Linear combination of distance-weighted Binary Cross-Entropy and Dice Loss.
6. **70-20-10 Data Split & Training Orchestrator**: 70% Train (ST, `shuffle=True`), 20% Validation (ST), 10% Final Test (GT). Includes bypass checks (`FORCE_TRAIN`, `FORCE_COMPILE_VIDEOS`).
7. **Instance Cell Tracking**: Centroid-based temporal matching that assigns consistent IDs across frames.
8. **Automated Essay Figures & Video Compiler**: Generates 21 high-resolution 300 DPI figures and 4 gridded 2x2 tracking videos.

---

## 📊 Experimental Results & Key Insights

Two primary experimental configurations were evaluated on the **DIC-C2DH-HeLa** dataset:
- **Baseline (A)**: Standard U-Net model trained with unweighted Combo Loss ($\alpha=0.5$) and basic flips.
- **Advanced (B)**: Model trained with Distance-Weighted Combo Loss and Elastic Deformation augmentation.

### 1. Test Dataset Metrics Summary (Gold Standard GT Test Set)

Mean values and **95% Bootstrap Confidence Intervals (2,000 iterations)**:

| Metric | Baseline Model (A) | Advanced Model (B) | Biological & Practical Significance |
| :--- | :---: | :---: | :--- |
| **Dice Coefficient** | **0.9064** [0.8268, 0.9489] | 0.9002 [0.8205, 0.9431] | Both models achieve high volumetric overlap ($>0.90$). |
| **IoU (Jaccard Index)** | **0.8543** [0.7667, 0.9029] | 0.8432 [0.7554, 0.8924] | Strong spatial consistency across test frames. |
| **Precision** | 0.9066 [0.8120, 0.9580] | **0.9067** [0.8105, 0.9597] | Low false positive rate for background pixels. |
| **Recall (Sensitivity)** | **0.9416** [0.9329, 0.9517] | 0.9287 [0.9187, 0.9398] | Baseline is area-greedy, capturing more border pixels. |
| **Hausdorff Distance (px)** | 38.71 px [28.29, 51.41] | **37.38 px** [27.34, 50.04] | **Advanced model reduces maximum boundary error**, improving contour alignment. |

### 2. Area vs. Topology Trade-Off
While the Baseline model achieves slightly higher Dice score by greedily predicting foreground pixels, it merges adjacent cells into single blobs. The Advanced model intentionally predicts background pixels in narrow gaps between touching cells. This small sacrifice in volumetric area significantly reduces boundary errors (**Hausdorff Distance 37.38 px vs 38.71 px**), which is critical for accurate downstream cell tracking.

---

## 🖼️ High-Resolution Comparative Figures

### 1. Cell Boundary Separation Detail
Visual confirmation of boundary handling. Baseline Exp A merges touching cells, whereas Advanced Exp B enforces background separation matching human Ground Truth.

![Boundary Separation Detail](DIC-C2DH-HeLa/images/essay_figure_boundary_separation_detail.png)

### 2. Sequence 01 Multi-Panel Comparison
Full progression comparing Raw, GT, ST, Model A, Model B, and Cell Tracking Maps for Sequence 01.

![Sequence 01 GT Comparison](DIC-C2DH-HeLa/images/essay_figure_gt_comparison_seq01.png)

### 3. Sequence 02 Multi-Panel Comparison
Evaluation on dense cellular fields in Sequence 02.

![Sequence 02 GT Comparison](DIC-C2DH-HeLa/images/essay_figure_gt_comparison_seq02.png)

---

## 🎥 Dynamic Cell Tracking Videos

The pipeline generates 2x2 comparison videos with live cell counts, Sobel edge magnitude, black segmentation maps, and centroid tracking overlays.

### 1. Training Sequence 01
[▶️ Watch Sequence 01 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq01.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq01.mp4" width="100%" controls></video>

### 2. Training Sequence 02
[▶️ Watch Sequence 02 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq02.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_seq02.mp4" width="100%" controls></video>

### 3. Test Sequence 01 (Official Unlabeled Challenge Set)
[▶️ Watch Test Sequence 01 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq01.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq01.mp4" width="100%" controls></video>

### 4. Test Sequence 02 (Official Unlabeled Challenge Set)
[▶️ Watch Test Sequence 02 Video](DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq02.mp4)
<video src="DIC-C2DH-HeLa/videos/unet_experiment_comparison_test_seq02.mp4" width="100%" controls></video>

### 5. Custom External Video Processing (`video.mp4`)
[▶️ Watch External Video Result](DIC-C2DH-HeLa/videos/video_segmented_comparison.mp4)
<video src="DIC-C2DH-HeLa/videos/video_segmented_comparison.mp4" width="100%" controls></video>

---

## 🛠 Usage & Execution

All experiments, tracking visualizations, bypass logic, and figure extraction are consolidated into a single master notebook:

```bash
# Open notebook in VS Code or Jupyter:
DIC-C2DH-HeLa/U-NET.ipynb
```

## 📖 References
*   Paper: [U-Net: Convolutional Networks for Biomedical Image Segmentation](Paper/u-net-biomedical-analysis.pdf)

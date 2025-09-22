# Multi-Method Audio Denoising Evaluation Tool

A comprehensive evaluation system for comparing the performance of multiple audio denoising methods using PESQ, STOI, and SNR metrics.

## Features

- **Multi-Method Evaluation**: Automatically evaluates all denoising methods present in the `outputs/` directory
- **Comprehensive Metrics**: Calculates PESQ, STOI, and SNR improvements for each method
- **Comparative Analysis**: Generates comparative charts and statistics across all methods
- **Flexible Processing**: Supports single method evaluation or full comparative analysis
- **Rich Visualizations**: Creates individual and comparative charts for all metrics
- **Data Export**: Saves detailed results to CSV format for further analysis
- **Improvement Scores Data**: Saves detailed improvement scores for each method in organized folders
- **Dual Best/Worst Audio Analysis**: Saves both cross-method and individual method best/worst audio files

## Supported Denoising Methods

The system automatically detects and evaluates all denoising methods in the `outputs/` directory:

- `spectral_subtraction_results/`
- `unet16k_results/`
- `wavelet_adaptive_results/`
- `wavelet_standard_results/`
- `wiener_results/`

## Directory Structure

```
evaluator/
├── main.py                 # Main evaluation script
├── audio_metrics.py        # Audio processing and metric calculation
├── evaluation_manager.py   # Results management and CSV export
├── visualization.py        # Chart generation and plotting
├── file_processor.py       # File operations and directory scanning
├── audio_saver.py         # Best/worst audio file management
├── test/
│   ├── clean/             # Clean reference audio files
│   └── noisy/             # Corrupted/noisy audio files
└── outputs/               # Denoised audio files by method
    ├── spectral_subtraction_results/
    ├── unet16k_results/
    ├── wavelet_adaptive_results/
    ├── wavelet_standard_results/
    └── wiener_results/
```

## Usage

### Multi-Method Evaluation (Default)

Evaluate all denoising methods present in the outputs directory:

```bash
python main.py
```

### Limited File Processing

Process only a subset of files for faster testing:

```bash
python main.py --max-files 50
```

### Single Method Evaluation

Evaluate only a specific denoising method:

```bash
python main.py --single-method unet16k_results
```

### Skip Audio File Saving

Disable saving of best/worst audio files:

```bash
python main.py --no-audio-save
```

### Command Line Options

- `--max-files N`: Process maximum N files per method (default: all files)
- `--sample N`: Alias for --max-files (for convenience)
- `--single-method METHOD`: Evaluate only the specified method
- `--no-audio-save`: Skip saving best/worst audio files

## Output Files

### CSV Results
- `evaluation_results_YYYYMMDD_HHMMSS.csv`: Detailed evaluation data for all methods

### Comparative Charts
- `pesq_comparison_YYYYMMDD_HHMMSS.png`: PESQ improvement comparison across methods
- `stoi_comparison_YYYYMMDD_HHMMSS.png`: STOI improvement comparison across methods
- `snr_comparison_YYYYMMDD_HHMMSS.png`: SNR improvement comparison across methods
- `combined_comparison_YYYYMMDD_HHMMSS.png`: Combined multi-metric comparison

### Individual Charts (Single Method Mode)
- `pesq_distribution_YYYYMMDD_HHMMSS.png`: PESQ improvement distribution
- `stoi_distribution_YYYYMMDD_HHMMSS.png`: STOI improvement distribution
- `snr_distribution_YYYYMMDD_HHMMSS.png`: SNR improvement distribution

### Improvement Scores Data
- `improvement_scores_YYYYMMDD_HHMMSS/`: Folder containing detailed improvement scores for each method
  - `{method_name}/`: Subfolder for each denoising method
    - `{method_name}_improvement_scores.json`: Detailed JSON data with all improvement scores
    - `{method_name}_summary.txt`: Human-readable summary with statistics

### Dual Best/Worst Audio Files
- `best_worst_audio_YYYYMMDD_HHMMSS/`: Folder containing both cross-method and individual method best/worst audio files
  - `cross_method/`: Best and worst performers across all methods
    - `PESQ/`: Best and worst PESQ improvement files across all methods
      - `best/`: Best PESQ improvement audio files (clean, corrupted, denoised)
      - `worst/`: Worst PESQ improvement audio files (clean, corrupted, denoised)
    - `STOI/`: Best and worst STOI improvement files across all methods
      - `best/`: Best STOI improvement audio files (clean, corrupted, denoised)
      - `worst/`: Worst STOI improvement audio files (clean, corrupted, denoised)
    - `SNR/`: Best and worst SNR improvement files across all methods
      - `best/`: Best SNR improvement audio files (clean, corrupted, denoised)
      - `worst/`: Worst SNR improvement audio files (clean, corrupted, denoised)
    - `cross_method_summary.txt`: Summary of best and worst performers across all methods
  - `individual_methods/`: Best and worst performers within each method
    - `{method_name}/`: Subfolder for each denoising method
      - `PESQ/`: Best and worst PESQ improvement files for this method
        - `best/`: Best PESQ improvement audio files for this method
        - `worst/`: Worst PESQ improvement audio files for this method
      - `STOI/`: Best and worst STOI improvement files for this method
        - `best/`: Best STOI improvement audio files for this method
        - `worst/`: Worst STOI improvement audio files for this method
      - `SNR/`: Best and worst SNR improvement files for this method
        - `best/`: Best SNR improvement audio files for this method
        - `worst/`: Worst SNR improvement audio files for this method
      - `{method_name}_summary.txt`: Summary of best and worst performers for this method
  - `overall_summary.txt`: Overview of all saved audio files and their organization

## Improvement Scores Data Structure

For each method, the system creates:

### JSON File Structure
```json
{
  "method_name": "unet16k",
  "total_files": 5,
  "evaluations": [
    {
      "filename": "p232_001",
      "pesq_improvement": 3.973974,
      "stoi_improvement": 0.941908,
      "snr_improvement": 12.871599,
      "timestamp": "2025-07-28T00:48:05.123456"
    }
  ],
  "statistics": {
    "pesq": {
      "mean": 3.054646,
      "std": 1.192798,
      "min": 1.370124,
      "max": 3.973974,
      "best_worst": {
        "best": {"filename": "p232_001", "score": 3.973974},
        "worst": {"filename": "p232_003", "score": 1.370124}
      }
    }
  }
}
```

### Summary Text File
Contains human-readable statistics including:
- Total files evaluated
- Mean, standard deviation, min, max for each metric
- Best and worst performing files for each metric

## Dual Best/Worst Analysis

The system provides two levels of analysis:

### Cross-Method Analysis
Identifies the absolute best and worst performers across all methods:

```
Cross-Method Results:
-------------------------
PESQ - Best: unet16k_results_p232_001 (unet16k)
PESQ - Worst: unet16k_results_p232_003 (unet16k)
STOI - Best: wavelet_adaptive_results_p232_003 (wavelet)
STOI - Worst: unet16k_results_p232_003 (unet16k)
SNR - Best: unet16k_results_p232_001 (unet16k)
SNR - Worst: spectral_subtraction_results_p232_003 (spectral)
```

### Individual Method Analysis
Identifies the best and worst performers within each method:

```
Best and Worst Audio Files for unet16k
==================================================

PESQ Improvement:
------------------------------
  🥇 Best: unet16k_results_p232_001
      Score: 3.973974
  🥉 Worst: unet16k_results_p232_003
      Score: 1.370124

STOI Improvement:
------------------------------
  🥇 Best: unet16k_results_p232_002
      Score: 0.941908
  🥉 Worst: unet16k_results_p232_003
      Score: 0.071554

SNR Improvement:
------------------------------
  🥇 Best: unet16k_results_p232_001
      Score: 12.871599
  🥉 Worst: unet16k_results_p232_002
      Score: 8.691353
```

## Metrics Explained

### PESQ (Perceptual Evaluation of Speech Quality)
- Range: 0-5 (higher is better)
- Measures perceptual quality of speech
- Compares denoised vs corrupted audio

### STOI (Short-Time Objective Intelligibility)
- Range: 0-1 (higher is better)
- Measures speech intelligibility
- Compares denoised vs corrupted audio

### SNR (Signal-to-Noise Ratio)
- Range: Negative to positive dB values
- Measures signal quality improvement
- Calculated as: SNR(corrupted vs clean) - SNR(denoised vs clean)

## Example Output

```
🔍 Multi-Method Denoising Performance Evaluation
============================================================
This evaluation compares all denoising methods present in outputs/
Higher scores indicate better denoising performance.

📋 Found 5 denoising methods:
   - spectral_subtraction_results
   - unet16k_results
   - wavelet_adaptive_results
   - wavelet_standard_results
   - wiener_results

📊 Comparative Performance Summary
============================================================
Method               PESQ Mean    STOI Mean    SNR Mean     Success Rate
--------------------------------------------------------------------------------
spectral_subtraction_results 1.5598       0.9154       1.3073       100.0       %
unet16k_results      2.3527       0.4096       11.8797      100.0       %
wavelet_adaptive_results 3.0353       0.9595       1.4589       100.0       %
wavelet_standard_results 3.0139       0.9306       0.0826       100.0       %
wiener_results       2.5418       0.8958       1.4439       100.0       %

🏆 Best Performing Methods:
----------------------------------------
🥇 Best PESQ: wavelet_adaptive_results (3.0353)
🥇 Best STOI: wavelet_adaptive_results (0.9595)
🥇 Best SNR:  unet16k_results (11.8797)

📁 Saving improvement scores data to: improvement_scores_20250728_004734
  ✓ spectral: 5 files processed
  ✓ unet16k: 5 files processed
  ✓ wavelet: 10 files processed
  ✓ wiener: 5 files processed
✅ Improvement scores data saved to improvement_scores_20250728_004734

📁 Saving best/worst audio files to: best_worst_audio_20250728_010202
  ✓ Best PESQ Improvement (unet16k): unet16k_results_p232_001
  ✓ Worst PESQ Improvement (unet16k): unet16k_results_p232_003
  ✓ Best STOI Improvement (wavelet): wavelet_adaptive_results_p232_003
  ✓ Worst STOI Improvement (unet16k): unet16k_results_p232_003
  ✓ Best SNR Improvement (unet16k): unet16k_results_p232_001
  ✓ Worst SNR Improvement (spectral): spectral_subtraction_results_p232_003
  ✓ Best PESQ Improvement (spectral): spectral_subtraction_results_p232_003
  ✓ Worst PESQ Improvement (spectral): spectral_subtraction_results_p232_002
  ✓ Best STOI Improvement (spectral): spectral_subtraction_results_p232_003
  ✓ Worst STOI Improvement (spectral): spectral_subtraction_results_p232_001
  ✓ Best SNR Improvement (spectral): spectral_subtraction_results_p232_001
  ✓ Worst SNR Improvement (spectral): spectral_subtraction_results_p232_003
  ✓ Best PESQ Improvement (unet16k): unet16k_results_p232_001
  ✓ Worst PESQ Improvement (unet16k): unet16k_results_p232_003
  ✓ Best STOI Improvement (unet16k): unet16k_results_p232_002
  ✓ Worst STOI Improvement (unet16k): unet16k_results_p232_003
  ✓ Best SNR Improvement (unet16k): unet16k_results_p232_001
  ✓ Worst SNR Improvement (unet16k): unet16k_results_p232_002
  ✓ Best PESQ Improvement (wavelet): wavelet_adaptive_results_p232_001
  ✓ Worst PESQ Improvement (wavelet): wavelet_standard_results_p232_003
  ✓ Best STOI Improvement (wavelet): wavelet_adaptive_results_p232_003
  ✓ Worst STOI Improvement (wavelet): wavelet_standard_results_p232_001
  ✓ Best SNR Improvement (wavelet): wavelet_adaptive_results_p232_002
  ✓ Worst SNR Improvement (wavelet): wavelet_standard_results_p232_003
  ✓ Best PESQ Improvement (wiener): wiener_results_p232_003
  ✓ Worst PESQ Improvement (wiener): wiener_results_p232_001
  ✓ Best STOI Improvement (wiener): wiener_results_p232_003
  ✓ Worst STOI Improvement (wiener): wiener_results_p232_001
  ✓ Best SNR Improvement (wiener): wiener_results_p232_001
  ✓ Worst SNR Improvement (wiener): wiener_results_p232_003
✅ Best/worst audio files saved to best_worst_audio_20250728_010202
   - Cross-method results: best_worst_audio_20250728_010202/cross_method
   - Individual method results: best_worst_audio_20250728_010202/individual_methods
```

## Requirements

- Python 3.8+
- Required packages (install via pip):
  - numpy
  - matplotlib
  - librosa
  - pesq
  - pystoi
  - soundfile
  - tqdm

## Installation

1. Clone or download the evaluation tool
2. Install required packages:
   ```bash
   pip install numpy matplotlib librosa pesq pystoi soundfile tqdm
   ```
3. Ensure your audio files are organized in the correct directory structure
4. Run the evaluation script

## Performance Notes

- Processing time scales linearly with the number of files
- Memory usage is minimal as files are processed one at a time
- For large datasets, consider using `--max-files` to limit processing
- The system automatically handles different audio durations by truncating to the shortest length

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Ensure all required packages are installed
2. **FileNotFoundError**: Check that all directories exist and contain .wav files
3. **Memory Issues**: Use `--max-files` to limit the number of files processed
4. **Audio Processing Errors**: Ensure audio files are valid and have consistent sample rates

### Debug Mode

For detailed error information, check the console output for specific error messages and file paths.

## Contributing

To add support for new denoising methods:

1. Place the denoised audio files in a new directory under `outputs/`
2. Ensure the directory name ends with `_results`
3. Run the evaluation script - it will automatically detect and evaluate the new method

## License

This evaluation tool is provided for research and educational purposes. 
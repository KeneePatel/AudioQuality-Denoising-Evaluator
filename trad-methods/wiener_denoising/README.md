# Adaptive Wiener Filter Audio Denoising

This implementation provides adaptive Wiener filtering for audio denoising, which uses frame-by-frame SNR estimation for optimal performance. This approach is more sophisticated than spectral subtraction and provides better results by adapting to local signal characteristics.

## Theory

The Wiener filter is an optimal linear filter that minimizes the mean square error between the desired signal and the filtered output. The Wiener filter transfer function is:

```
H(f) = P_ss(f) / (P_ss(f) + P_nn(f))
```

where:
- `P_ss(f)` is the power spectral density of the clean signal
- `P_nn(f)` is the power spectral density of the noise

This implementation uses **adaptive SNR estimation** that updates the signal PSD estimate for each frame, providing better performance than fixed-parameter approaches.

## Key Features

- **Adaptive SNR Estimation**: Frame-by-frame signal PSD estimation
- **Smoothing Control**: Configurable smoothing factor for SNR estimates
- **Flexible Parameters**: Configurable noise estimation and STFT parameters
- **Easy-to-Use**: Simple utility functions for quick denoising
- **Visualization Support**: Optional plotting and comparison tools

## Functions

### `wiener_filter_denoise()`
Main adaptive Wiener filtering implementation with frame-by-frame SNR estimation.

**Parameters:**
- `audio_path`: Path to the noisy audio file
- `noise_start_time`: Start time for noise estimation (seconds)
- `noise_duration`: Duration for noise estimation (seconds)
- `frame_length`: FFT frame length (default: 2048)
- `hop_length`: Hop length for STFT (default: 512)
- `smoothing_factor`: Smoothing factor for SNR estimation (0-1, default: 0.9)

### `denoise_audio_file()`
Simple utility function for easy audio denoising.

**Parameters:**
- `input_path`: Path to the noisy audio file
- `output_path`: Path for the denoised output file (optional)
- `noise_start_time`: Start time for noise estimation (seconds)
- `noise_duration`: Duration for noise estimation (seconds)
- `frame_length`: FFT frame length
- `hop_length`: Hop length for STFT
- `smoothing_factor`: Smoothing factor for SNR estimation (0-1)

## Usage Examples

### Basic Usage

```python
from main import denoise_audio_file

# Denoise an audio file with default parameters
output_path = denoise_audio_file(
    input_path="../test/noisy/p232_001.wav"
)
```

### Advanced Usage

```python
from main import wiener_filter_denoise, save_denoised_audio

# Perform adaptive Wiener filtering with custom parameters
original, denoised, sr = wiener_filter_denoise(
    audio_path="../test/noisy/p232_001.wav",
    noise_start_time=0.0,
    noise_duration=1.0,
    frame_length=2048,
    hop_length=512,
    smoothing_factor=0.9  # Higher = more stable estimates
)

# Save the denoised audio
save_denoised_audio(denoised, sr, "denoised_output.wav")
```

### Custom Smoothing

```python
# More responsive to changes (lower smoothing)
denoise_audio_file(
    input_path="../test/noisy/p232_001.wav",
    smoothing_factor=0.7
)

# More stable estimates (higher smoothing)
denoise_audio_file(
    input_path="../test/noisy/p232_001.wav",
    smoothing_factor=0.95
)
```

## Parameter Tuning

### Smoothing Factor
- **High smoothing (0.9-0.95)**: More stable SNR estimates, less responsive to changes
- **Medium smoothing (0.8-0.9)**: Balanced approach (default)
- **Low smoothing (0.7-0.8)**: More responsive to changes, may be noisier

### Noise Estimation
- **noise_start_time**: Start time of noise-only segment
- **noise_duration**: Duration of noise-only segment for estimation
- Choose a segment with only noise (no speech/music)

### STFT Parameters
- **frame_length**: Larger values provide better frequency resolution
- **hop_length**: Smaller values provide better time resolution
- Typical values: frame_length=2048, hop_length=512

## Why Adaptive Wiener Filtering?

| Aspect | Basic Wiener Filter | Adaptive Wiener Filter |
|--------|-------------------|----------------------|
| **SNR Estimation** | Fixed global estimate | Frame-by-frame adaptive |
| **Performance** | Good for stationary noise | Better for varying conditions |
| **Adaptivity** | Limited | High - adapts to local SNR |
| **Complexity** | Simple | Moderate but more effective |

## Files

- `main.py`: Main implementation with adaptive Wiener filtering
- `example.py`: Example script demonstrating different usage scenarios
- `README.md`: This documentation file

## Dependencies

- numpy
- librosa
- soundfile
- matplotlib (for visualization)

## Running the Examples

```bash
# Run the main implementation
python main.py

# Run the example script
python example.py
```

## Output Files

The implementation generates several output files:
- `wiener_denoised_*.wav`: Standard adaptive Wiener filtering results
- `high_smoothing_wiener.wav`: High smoothing (stable) results
- `low_smoothing_wiener.wav`: Low smoothing (responsive) results
- `custom_noise_wiener.wav`: Custom noise estimation results
- `custom_stft_wiener.wav`: Custom STFT parameters results

## Performance Tips

1. **Smoothing Factor**: Start with 0.9, adjust based on noise characteristics
   - For stationary noise: use higher smoothing (0.9-0.95)
   - For varying noise: use lower smoothing (0.7-0.8)

2. **Noise Estimation**: Choose a segment with only noise
   - Avoid segments with speech or music
   - Use 0.5-1.0 seconds for noise estimation

3. **STFT Parameters**: Balance between resolution and processing speed
   - frame_length=2048: Good frequency resolution
   - hop_length=512: Good time resolution

## Notes

- The adaptive Wiener filter requires noise estimation from a noise-only segment
- Frame-by-frame SNR estimation provides better performance than fixed estimates
- The smoothing factor is crucial for optimal performance
- The implementation includes proper handling of audio length and phase preservation
- This approach is more sophisticated than spectral subtraction and provides better results 
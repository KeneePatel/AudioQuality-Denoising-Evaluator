import numpy as np
import librosa
import soundfile as sf
from typing import Tuple
import matplotlib.pyplot as plt


def wiener_filter_denoise(
    audio_path: str,
    noise_start_time: float = 0.0,
    noise_duration: float = 1.0,
    frame_length: int = 2048,
    hop_length: int = 512,
    smoothing_factor: float = 0.9
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Perform Wiener filtering denoising on an audio file using adaptive SNR estimation.
    
    This implementation uses frame-by-frame adaptive SNR estimation for optimal performance.
    The Wiener filter transfer function is:
    
    H(f) = P_ss(f) / (P_ss(f) + P_nn(f))
    
    where P_ss(f) is the power spectral density of the clean signal and
    P_nn(f) is the power spectral density of the noise.
    
    Args:
        audio_path: Path to the noisy audio file
        noise_start_time: Start time (in seconds) of noise-only segment for noise estimation
        noise_duration: Duration (in seconds) of noise-only segment
        frame_length: FFT frame length
        hop_length: Hop length for STFT
        smoothing_factor: Smoothing factor for SNR estimation (0-1, higher = more smoothing)
        
    Returns:
        Tuple of (original_audio, denoised_audio, sample_rate)
    """
    
    # Load audio file
    audio, sr = librosa.load(audio_path, sr=None)
    
    # Convert time to samples
    noise_start_sample = int(noise_start_time * sr)
    noise_end_sample = int((noise_start_time + noise_duration) * sr)
    
    # Extract noise-only segment
    noise_segment = audio[noise_start_sample:noise_end_sample]
    
    # Compute STFT for noise segment
    noise_stft = librosa.stft(noise_segment, n_fft=frame_length, hop_length=hop_length)
    noise_magnitude = np.abs(noise_stft)
    
    # Estimate noise power spectral density (PSD)
    noise_psd = np.mean(noise_magnitude ** 2, axis=1, keepdims=True)
    
    # Compute STFT for full audio
    audio_stft = librosa.stft(audio, n_fft=frame_length, hop_length=hop_length)
    audio_magnitude = np.abs(audio_stft)
    audio_phase = np.angle(audio_stft)
    
    # Initialize arrays for adaptive processing
    num_frames = audio_magnitude.shape[1]
    num_freq_bins = audio_magnitude.shape[0]
    
    # Initialize signal PSD estimate
    signal_psd_estimate = np.zeros_like(audio_magnitude)
    
    # Adaptive SNR estimation for each frame
    for frame_idx in range(num_frames):
        # Estimate signal PSD for current frame
        frame_magnitude = audio_magnitude[:, frame_idx:frame_idx+1]
        frame_signal_psd = np.maximum(frame_magnitude ** 2 - noise_psd, 0)
        
        # Smooth the estimate using exponential smoothing
        if frame_idx == 0:
            signal_psd_estimate[:, frame_idx] = frame_signal_psd.flatten()
        else:
            signal_psd_estimate[:, frame_idx] = (
                smoothing_factor * signal_psd_estimate[:, frame_idx-1] + 
                (1 - smoothing_factor) * frame_signal_psd.flatten()
            )
    
    # Compute Wiener filter
    wiener_filter = signal_psd_estimate / (signal_psd_estimate + noise_psd)
    
    # Apply Wiener filter to magnitude spectrum
    denoised_magnitude = audio_magnitude * wiener_filter
    
    # Reconstruct complex STFT
    denoised_stft = denoised_magnitude * np.exp(1j * audio_phase)
    
    # Inverse STFT to get denoised audio
    denoised_audio = librosa.istft(denoised_stft, hop_length=hop_length)
    
    # Ensure same length as original
    if len(denoised_audio) < len(audio):
        denoised_audio = np.pad(denoised_audio, (0, len(audio) - len(denoised_audio)))
    elif len(denoised_audio) > len(audio):
        denoised_audio = denoised_audio[:len(audio)]
    
    return audio, denoised_audio, sr


def save_denoised_audio(
    denoised_audio: np.ndarray,
    sample_rate: int,
    output_path: str
) -> None:
    """
    Save denoised audio to file.
    
    Args:
        denoised_audio: Denoised audio array
        sample_rate: Sample rate
        output_path: Output file path
    """
    sf.write(output_path, denoised_audio, sample_rate)
    print(f"Denoised audio saved to: {output_path}")


def plot_comparison(
    original: np.ndarray,
    denoised: np.ndarray,
    sample_rate: int,
    title: str = "Wiener Filter Denoising Comparison"
) -> None:
    """
    Plot comparison between original and denoised audio.
    
    Args:
        original: Original audio array
        denoised: Denoised audio array
        sample_rate: Sample rate
        title: Plot title
    """
    # Create time axis
    time = np.arange(len(original)) / sample_rate
    
    # Create subplots
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 8))
    
    # Plot waveforms
    ax1.plot(time, original, 'b-', alpha=0.7, label='Original')
    ax1.plot(time, denoised, 'r-', alpha=0.7, label='Denoised')
    ax1.set_xlabel('Time (s)')
    ax1.set_ylabel('Amplitude')
    ax1.set_title('Waveform Comparison')
    ax1.legend()
    ax1.grid(True)
    
    # Plot spectrograms
    original_stft = librosa.stft(original, n_fft=2048, hop_length=512)
    denoised_stft = librosa.stft(denoised, n_fft=2048, hop_length=512)
    
    librosa.display.specshow(
        librosa.amplitude_to_db(np.abs(original_stft), ref=np.max),
        y_axis='log', x_axis='time', sr=sample_rate, ax=ax2
    )
    ax2.set_title('Original Spectrogram')
    ax2.set_ylabel('Frequency (Hz)')
    
    librosa.display.specshow(
        librosa.amplitude_to_db(np.abs(denoised_stft), ref=np.max),
        y_axis='log', x_axis='time', sr=sample_rate, ax=ax3
    )
    ax3.set_title('Denoised Spectrogram')
    ax3.set_ylabel('Frequency (Hz)')
    ax3.set_xlabel('Time (s)')
    
    plt.tight_layout()
    plt.savefig('wiener_denoising_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()


def denoise_audio_file(
    input_path: str,
    output_path: str = None,
    noise_start_time: float = 0.0,
    noise_duration: float = 1.0,
    frame_length: int = 2048,
    hop_length: int = 512,
    smoothing_factor: float = 0.9
) -> str:
    """
    Denoise an audio file using adaptive Wiener filtering.
    
    Args:
        input_path: Path to the noisy audio file
        output_path: Path for the denoised output file (optional)
        noise_start_time: Start time for noise estimation (seconds)
        noise_duration: Duration for noise estimation (seconds)
        frame_length: FFT frame length
        hop_length: Hop length for STFT
        smoothing_factor: Smoothing factor for SNR estimation (0-1)
        
    Returns:
        Path to the saved denoised audio file
    """
    
    if output_path is None:
        # Generate output filename based on input
        import os
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_path = f"wiener_denoised_{base_name}.wav"
    
    try:
        original, denoised, sr = wiener_filter_denoise(
            audio_path=input_path,
            noise_start_time=noise_start_time,
            noise_duration=noise_duration,
            frame_length=frame_length,
            hop_length=hop_length,
            smoothing_factor=smoothing_factor
        )
        
        # Save denoised audio
        save_denoised_audio(denoised, sr, output_path)
        
        print(f"Successfully denoised {input_path}")
        print(f"Output saved to: {output_path}")
        print(f"Audio length: {len(denoised)/sr:.2f} seconds")
        
        return output_path
        
    except Exception as e:
        print(f"Error denoising {input_path}: {e}")
        raise


if __name__ == "__main__":
    test_file = "../test/noisy/p232_001.wav"
    
    try:
        print("=== Adaptive Wiener Filter Denoising ===")
        
        # Perform Wiener filtering denoising
        original, denoised, sr = wiener_filter_denoise(
            audio_path=test_file,
            noise_start_time=0.0,  # Use first second as noise estimate
            noise_duration=1.0,
            frame_length=2048,
            hop_length=512,
            smoothing_factor=0.9
        )
        
        print(f"Processing completed!")
        print(f"Original audio length: {len(original)/sr:.2f} seconds")
        print(f"Denoised audio length: {len(denoised)/sr:.2f} seconds")
        print(f"Sample rate: {sr} Hz")
        
        # Save denoised audio
        output_file = "wiener_denoised_p232_001.wav"
        save_denoised_audio(denoised, sr, output_file)
        
        # Demonstrate the utility function
        print("\n=== Using Utility Function ===")
        denoise_audio_file(
            input_path=test_file,
            smoothing_factor=0.9
        )
        
        # Plot comparison (uncomment if matplotlib is available)
        # plot_comparison(original, denoised, sr, "Wiener Filter Denoising")
        
    except FileNotFoundError:
        print(f"Error: Could not find test file {test_file}")
        print("Please ensure the test file exists in the specified path.")
    except Exception as e:
        print(f"Error during processing: {e}")
        import traceback
        traceback.print_exc()

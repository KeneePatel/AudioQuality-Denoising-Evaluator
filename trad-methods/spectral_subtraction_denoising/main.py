import numpy as np
import librosa
import soundfile as sf
from typing import Tuple


def spectral_subtraction_denoise(
    audio_path: str,
    noise_start_time: float = 0.0,
    noise_duration: float = 1.0,
    alpha: float = 2.0,
    beta: float = 0.01,
    frame_length: int = 2048,
    hop_length: int = 512
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Perform spectral subtraction denoising on an audio file.
    
    Args:
        audio_path: Path to the noisy audio file
        noise_start_time: Start time (in seconds) of noise-only segment for noise estimation
        noise_duration: Duration (in seconds) of noise-only segment
        alpha: Spectral subtraction parameter (typically 1-3)
        beta: Spectral floor parameter (prevents negative values)
        frame_length: FFT frame length
        hop_length: Hop length for STFT
        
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
    
    # Estimate noise spectrum (mean across time)
    estimated_noise_spectrum = np.mean(noise_magnitude, axis=1, keepdims=True)
    
    # Compute STFT for full audio
    audio_stft = librosa.stft(audio, n_fft=frame_length, hop_length=hop_length)
    audio_magnitude = np.abs(audio_stft)
    audio_phase = np.angle(audio_stft)
    
    # Perform spectral subtraction
    # |Y(f)| = |X(f)| - α * |N(f)|
    # where |Y(f)| is the denoised magnitude, |X(f)| is the noisy magnitude,
    # |N(f)| is the estimated noise magnitude, and α is the subtraction factor
    
    denoised_magnitude = audio_magnitude - alpha * estimated_noise_spectrum
    
    # Apply spectral floor to prevent negative values
    denoised_magnitude = np.maximum(denoised_magnitude, beta * audio_magnitude)
    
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





if __name__ == "__main__":
    test_file = "../test/noisy/p232_001.wav"
    
    try:
        # Perform spectral subtraction denoising
        original, denoised, sr = spectral_subtraction_denoise(
            audio_path=test_file,
            noise_start_time=0.0,  # Use first second as noise estimate
            noise_duration=1.0,
            alpha=2.0,  # Spectral subtraction factor
            beta=0.01,  # Spectral floor
            frame_length=2048,
            hop_length=512
        )
        
        print(f"Processing completed!")
        print(f"Original audio length: {len(original)/sr:.2f} seconds")
        print(f"Denoised audio length: {len(denoised)/sr:.2f} seconds")
        print(f"Sample rate: {sr} Hz")
        
        # Save denoised audio
        output_file = "denoised_p232_001.wav"
        save_denoised_audio(denoised, sr, output_file)
        
    except FileNotFoundError:
        print(f"Error: Could not find test file {test_file}")
        print("Please ensure the test file exists in the specified path.")
    except Exception as e:
        print(f"Error during processing: {e}")

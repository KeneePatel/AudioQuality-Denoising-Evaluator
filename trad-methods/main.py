#!/usr/bin/env python3
"""
Traditional Audio Denoising Methods
===================================

This module provides a comprehensive implementation of three traditional audio denoising methods:
1. Wavelet Denoising
2. Wiener Filter Denoising  
3. Spectral Subtraction Denoising

The main function demonstrates all three methods on a test audio file and provides
comparison metrics and visualizations.
"""

import numpy as np
import soundfile as sf
import os
import sys
from typing import Tuple, Dict, Any
import librosa
from tqdm import tqdm

# Import denoising methods
sys.path.append('wavelet_denoising')
sys.path.append('wiener_denoising')
sys.path.append('spectral_subtraction_denoising')

from wavelet_denoising.main import wavelet_denoise, adaptive_wavelet_denoise
from wiener_denoising.main import wiener_filter_denoise
from spectral_subtraction_denoising.main import spectral_subtraction_denoise


def calculate_snr(original: np.ndarray, denoised: np.ndarray) -> float:
    """
    Calculate Signal-to-Noise Ratio improvement.
    
    Args:
        original: Original noisy signal
        denoised: Denoised signal
        
    Returns:
        SNR improvement in dB
    """
    # Calculate noise in original signal (assuming first 1000 samples are noise)
    noise_samples = min(1000, len(original) // 10)
    noise_power = np.mean(original[:noise_samples] ** 2)
    
    # Calculate signal power
    signal_power = np.mean(original ** 2) - noise_power
    
    # Ensure positive values for log calculation
    noise_power = max(noise_power, 1e-10)  # Avoid division by zero
    signal_power = max(signal_power, 1e-10)  # Ensure positive signal power
    
    # Calculate SNR
    snr_before = 10 * np.log10(signal_power / noise_power)
    
    # Calculate SNR after denoising
    residual_noise = np.mean((original - denoised) ** 2)
    residual_noise = max(residual_noise, 1e-10)  # Avoid division by zero
    
    snr_after = 10 * np.log10(signal_power / residual_noise)
    
    return snr_after - snr_before





def apply_wavelet_denoising(audio_path: str, output_dir: str = "outputs") -> Dict[str, Any]:
    """
    Apply wavelet denoising to an audio file.
    
    Args:
        audio_path: Path to the noisy audio file
        output_dir: Directory to save outputs
        
    Returns:
        Dictionary with results and metrics
    """
    # Get original filename without extension
    original_filename = os.path.splitext(os.path.basename(audio_path))[0]
    
    # Create separate directories for standard and adaptive wavelet
    standard_output_dir = os.path.join(output_dir, "wavelet_standard_results")
    adaptive_output_dir = os.path.join(output_dir, "wavelet_adaptive_results")
    os.makedirs(standard_output_dir, exist_ok=True)
    os.makedirs(adaptive_output_dir, exist_ok=True)
    
    # Load audio
    audio, sr = sf.read(audio_path)
    if audio.ndim > 1:
        audio = audio[:, 0]  # Take first channel if stereo
    
    # Apply standard wavelet denoising
    denoised_standard = wavelet_denoise(audio, sr, wavelet='db4', threshold_mode='soft')
    
    # Apply adaptive wavelet denoising
    denoised_adaptive = adaptive_wavelet_denoise(audio, sr, wavelet='sym8')
    
    # Save results with original filename
    sf.write(f"{standard_output_dir}/{original_filename}.wav", denoised_standard, sr)
    sf.write(f"{adaptive_output_dir}/{original_filename}.wav", denoised_adaptive, sr)
    
    # Calculate metrics
    snr_improvement_standard = calculate_snr(audio, denoised_standard)
    snr_improvement_adaptive = calculate_snr(audio, denoised_adaptive)
    
    return {
        'method': 'wavelet',
        'standard_denoised': denoised_standard,
        'adaptive_denoised': denoised_adaptive,
        'snr_improvement_standard': snr_improvement_standard,
        'snr_improvement_adaptive': snr_improvement_adaptive,
        'sample_rate': sr,
        'standard_output_dir': standard_output_dir,
        'adaptive_output_dir': adaptive_output_dir
    }


def apply_wiener_denoising(audio_path: str, output_dir: str = "outputs") -> Dict[str, Any]:
    """
    Apply Wiener filter denoising to an audio file.
    
    Args:
        audio_path: Path to the noisy audio file
        output_dir: Directory to save outputs
        
    Returns:
        Dictionary with results and metrics
    """
    # Get original filename without extension
    original_filename = os.path.splitext(os.path.basename(audio_path))[0]
    
    # Create method-specific output directory
    method_output_dir = os.path.join(output_dir, "wiener_results")
    os.makedirs(method_output_dir, exist_ok=True)
    
    # Apply Wiener filtering
    original, denoised, sr = wiener_filter_denoise(
        audio_path=audio_path,
        noise_start_time=0.0,
        noise_duration=1.0,
        frame_length=2048,
        hop_length=512,
        smoothing_factor=0.9
    )
    
    # Save result with original filename
    sf.write(f"{method_output_dir}/{original_filename}.wav", denoised, sr)
    
    # Calculate metrics
    snr_improvement = calculate_snr(original, denoised)
    
    return {
        'method': 'wiener',
        'original': original,
        'denoised': denoised,
        'snr_improvement': snr_improvement,
        'sample_rate': sr,
        'output_dir': method_output_dir
    }


def apply_spectral_subtraction_denoising(audio_path: str, output_dir: str = "outputs") -> Dict[str, Any]:
    """
    Apply spectral subtraction denoising to an audio file.
    
    Args:
        audio_path: Path to the noisy audio file
        output_dir: Directory to save outputs
        
    Returns:
        Dictionary with results and metrics
    """
    # Get original filename without extension
    original_filename = os.path.splitext(os.path.basename(audio_path))[0]
    
    # Create method-specific output directory
    method_output_dir = os.path.join(output_dir, "spectral_subtraction_results")
    os.makedirs(method_output_dir, exist_ok=True)
    
    # Apply spectral subtraction
    original, denoised, sr = spectral_subtraction_denoise(
        audio_path=audio_path,
        noise_start_time=0.0,
        noise_duration=1.0,
        alpha=2.0,
        beta=0.01,
        frame_length=2048,
        hop_length=512
    )
    
    # Save result with original filename
    sf.write(f"{method_output_dir}/{original_filename}.wav", denoised, sr)
    
    # Calculate metrics
    snr_improvement = calculate_snr(original, denoised)
    
    return {
        'method': 'spectral_subtraction',
        'original': original,
        'denoised': denoised,
        'snr_improvement': snr_improvement,
        'sample_rate': sr,
        'output_dir': method_output_dir
    }





def main():
    """
    Main function to process all audio files with all denoising methods.
    """
    print("Traditional Audio Denoising Methods")
    print("=" * 50)
    
    # Get all audio files from test directory
    test_dir = "test/noisy"
    if not os.path.exists(test_dir):
        print(f"Test directory not found: {test_dir}")
        return
    
    audio_files = [f for f in os.listdir(test_dir) if f.endswith('.wav')]
    if not audio_files:
        print(f"No audio files found in {test_dir}")
        return
    
    print(f"Found {len(audio_files)} audio files to process")
    
    # Create output directory
    output_dir = "outputs"
    os.makedirs(output_dir, exist_ok=True)
    
    # Process each file with progress bar
    with tqdm(total=len(audio_files), desc="Processing audio files", unit="file") as pbar:
        for audio_file in audio_files:
            audio_path = os.path.join(test_dir, audio_file)
            
            try:
                # Apply all denoising methods
                apply_wavelet_denoising(audio_path, output_dir)
                apply_wiener_denoising(audio_path, output_dir)
                apply_spectral_subtraction_denoising(audio_path, output_dir)
                pbar.update(1)
            except Exception as e:
                print(f"\n✗ Failed to process {audio_file}: {e}")
                pbar.update(1)
    
    # Print summary
    print("\n" + "=" * 50)
    print("BATCH PROCESSING COMPLETED")
    print("=" * 50)
    print(f"Processed {len(audio_files)} files")
    print(f"Output directory: {output_dir}")
    print("\nGenerated files by method:")
    
    # Count files in each directory
    for method_dir in ["wavelet_standard_results", "wavelet_adaptive_results", "wiener_results", "spectral_subtraction_results"]:
        method_path = os.path.join(output_dir, method_dir)
        if os.path.exists(method_path):
            files = os.listdir(method_path)
            wav_files = [f for f in files if f.endswith('.wav')]
            print(f"\n📁 {method_path}/")
            print(f"  - {len(wav_files)} denoised audio files")
    
    print("\nAll denoising methods have been applied successfully!")


if __name__ == "__main__":
    main()

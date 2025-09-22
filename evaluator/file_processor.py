"""
File Processor Module
Handles file operations, directory scanning, and batch processing.
"""

import os
from typing import List, Tuple
from tqdm import tqdm

def find_common_files(clean_dir: str, corrupted_dir: str, denoised_dir: str) -> List[str]:
    """
    Find common files across the three directories.
    
    Args:
        clean_dir: Directory containing clean audio files
        corrupted_dir: Directory containing corrupted audio files
        denoised_dir: Directory containing denoised audio files
    
    Returns:
        List of common filenames (without extension)
    """
    # Get all files from each directory
    clean_files = set()
    corrupted_files = set()
    denoised_files = set()
    
    # Scan clean directory
    if os.path.exists(clean_dir):
        for file in os.listdir(clean_dir):
            if file.endswith('.wav'):
                clean_files.add(os.path.splitext(file)[0])
    
    # Scan corrupted directory
    if os.path.exists(corrupted_dir):
        for file in os.listdir(corrupted_dir):
            if file.endswith('.wav'):
                corrupted_files.add(os.path.splitext(file)[0])
    
    # Scan denoised directory
    if os.path.exists(denoised_dir):
        for file in os.listdir(denoised_dir):
            if file.endswith('.wav'):
                denoised_files.add(os.path.splitext(file)[0])
    
    # Find common files
    common_files = clean_files.intersection(corrupted_files).intersection(denoised_files)
    
    return sorted(list(common_files))

def get_denoising_methods() -> List[str]:
    """
    Get all denoising methods from the outputs directory.
    
    Returns:
        List of denoising method names
    """
    outputs_dir = "outputs"
    methods = []
    
    if not os.path.exists(outputs_dir):
        return methods
    
    for item in os.listdir(outputs_dir):
        item_path = os.path.join(outputs_dir, item)
        if os.path.isdir(item_path):
            # Check if directory contains .wav files
            has_wav_files = any(file.endswith('.wav') for file in os.listdir(item_path))
            if has_wav_files:
                methods.append(item)
    
    return sorted(methods)

def get_file_paths(base_dir: str, filename: str) -> str:
    """
    Construct full file path for a given filename.
    
    Args:
        base_dir: Base directory path
        filename: Filename (without extension)
    
    Returns:
        Full file path with .wav extension
    """
    return os.path.join(base_dir, f"{filename}.wav")

def validate_directories(clean_dir: str, corrupted_dir: str, denoised_dir: str) -> bool:
    """
    Validate that all required directories exist.
    
    Args:
        clean_dir: Directory containing clean audio files
        corrupted_dir: Directory containing corrupted audio files
        denoised_dir: Directory containing denoised audio files
    
    Returns:
        True if all directories exist, False otherwise
    """
    directories = [clean_dir, corrupted_dir, denoised_dir]
    
    for directory in directories:
        if not os.path.exists(directory):
            print(f"✗ Directory not found: {directory}")
            return False
    
    print("✓ All directories found")
    return True

def count_files_in_directory(directory: str) -> int:
    """
    Count the number of .wav files in a directory.
    
    Args:
        directory: Directory path to count files in
    
    Returns:
        Number of .wav files found
    """
    if not os.path.exists(directory):
        return 0
    
    count = 0
    for file in os.listdir(directory):
        if file.endswith('.wav'):
            count += 1
    
    return count

def print_directory_summary(clean_dir: str, corrupted_dir: str, denoised_dir: str) -> None:
    """
    Print a summary of files found in each directory.
    
    Args:
        clean_dir: Directory containing clean audio files
        corrupted_dir: Directory containing corrupted audio files
        denoised_dir: Directory containing denoised audio files
    """
    print("\n📁 Directory Summary:")
    print(f"   Clean files: {count_files_in_directory(clean_dir)}")
    print(f"   Corrupted files: {count_files_in_directory(corrupted_dir)}")
    print(f"   Denoised files: {count_files_in_directory(denoised_dir)}")
    
    common_files = find_common_files(clean_dir, corrupted_dir, denoised_dir)
    print(f"   Common files for evaluation: {len(common_files)}")
    
    if len(common_files) > 0:
        print(f"   Sample files: {common_files[:5]}{'...' if len(common_files) > 5 else ''}")
    print() 
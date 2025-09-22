"""
Visualization Module
Handles all chart creation and plotting functions for evaluation results.
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from typing import List, Dict

def create_pesq_bar_chart(evaluation_names: List[str], pesq_scores: List[float]) -> None:
    """
    Create PESQ histogram showing distribution of improvement scores.
    X-axis: PESQ score ranges (0-1, 1-2, 2-3, etc.)
    Y-axis: Number of files in each range
    """
    # Filter out NaN values
    valid_scores = [score for score in pesq_scores if not np.isnan(score)]

    if not valid_scores:
        print("✗ No valid PESQ scores available")
        return

    # Create the plot
    plt.figure(figsize=(12, 8))

    # Define PESQ ranges for histogram bins
    pesq_ranges = [
        (0, 1, '0-1', 'red'),
        (1, 2, '1-2', 'orange'),
        (2, 3, '2-3', 'yellow'),
        (3, 4, '3-4', 'lightgreen'),
        (4, 5, '4-5', 'green')
    ]

    # Count files in each range
    range_counts = []
    range_labels = []
    colors = []

    for min_val, max_val, label, color in pesq_ranges:
        count = sum(1 for score in valid_scores if min_val <= score < max_val)
        range_counts.append(count)
        range_labels.append(label)
        colors.append(color)

    # Create the histogram bars
    bars = plt.bar(range_labels, range_counts, color=colors, alpha=0.7, edgecolor='black')

    # Customize the plot
    plt.title('PESQ Improvement Distribution\n(Higher scores = Better denoising performance)',
              fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('PESQ Improvement Range', fontweight='bold')
    plt.ylabel('Number of Audio Files', fontweight='bold')
    plt.xticks(rotation=0)
    plt.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bar, count in zip(bars, range_counts):
        if count > 0:
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    str(count), ha='center', va='bottom', fontweight='bold')

    # Add total count annotation
    total_files = len(valid_scores)
    plt.text(0.02, 0.98, f'Total Files: {total_files}', transform=plt.gca().transAxes,
             fontsize=12, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.tight_layout()

    # Save the plot
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"pesq_distribution_{timestamp}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✓ PESQ distribution chart saved as {filename}")

    plt.close()

def create_stoi_bar_chart(evaluation_names: List[str], stoi_scores: List[float]) -> None:
    """
    Create STOI histogram showing distribution of improvement scores.
    X-axis: STOI score ranges (0-0.2, 0.2-0.4, 0.4-0.6, etc.)
    Y-axis: Number of files in each range
    """
    # Filter out NaN values
    valid_scores = [score for score in stoi_scores if not np.isnan(score)]

    if not valid_scores:
        print("✗ No valid STOI scores available")
        return

    # Create the plot
    plt.figure(figsize=(12, 8))

    # Define STOI ranges for histogram bins
    stoi_ranges = [
        (0, 0.2, '0-0.2', 'red'),
        (0.2, 0.4, '0.2-0.4', 'orange'),
        (0.4, 0.6, '0.4-0.6', 'yellow'),
        (0.6, 0.8, '0.6-0.8', 'lightgreen'),
        (0.8, 1.0, '0.8-1.0', 'green')
    ]

    # Count files in each range
    range_counts = []
    range_labels = []
    colors = []

    for min_val, max_val, label, color in stoi_ranges:
        count = sum(1 for score in valid_scores if min_val <= score < max_val)
        range_counts.append(count)
        range_labels.append(label)
        colors.append(color)

    # Create the histogram bars
    bars = plt.bar(range_labels, range_counts, color=colors, alpha=0.7, edgecolor='black')

    # Customize the plot
    plt.title('STOI Improvement Distribution\n(Higher scores = Better denoising performance)',
              fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('STOI Improvement Range', fontweight='bold')
    plt.ylabel('Number of Audio Files', fontweight='bold')
    plt.xticks(rotation=0)
    plt.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bar, count in zip(bars, range_counts):
        if count > 0:
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    str(count), ha='center', va='bottom', fontweight='bold')

    # Add total count annotation
    total_files = len(valid_scores)
    plt.text(0.02, 0.98, f'Total Files: {total_files}', transform=plt.gca().transAxes,
             fontsize=12, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.tight_layout()

    # Save the plot
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"stoi_distribution_{timestamp}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✓ STOI distribution chart saved as {filename}")

    plt.close()

def create_snr_bar_chart(evaluation_names: List[str], snr_scores: List[float]) -> None:
    """
    Create SNR histogram showing distribution of improvement scores.
    X-axis: SNR score ranges (-10-0, 0-10, 10-20, etc.)
    Y-axis: Number of files in each range
    """
    # Filter out NaN values
    valid_scores = [score for score in snr_scores if not np.isnan(score)]

    if not valid_scores:
        print("✗ No valid SNR scores available")
        return

    # Create the plot
    plt.figure(figsize=(12, 8))

    # Define SNR improvement ranges for histogram bins
    snr_ranges = [
        (-20, -10, '-20 to -10', 'red'),
        (-10, 0, '-10 to 0', 'orange'),
        (0, 10, '0 to 10', 'yellow'),
        (10, 20, '10 to 20', 'lightgreen'),
        (20, 30, '20 to 30', 'green')
    ]

    # Count files in each range
    range_counts = []
    range_labels = []
    colors = []

    for min_val, max_val, label, color in snr_ranges:
        count = sum(1 for score in valid_scores if min_val <= score < max_val)
        range_counts.append(count)
        range_labels.append(label)
        colors.append(color)

    # Create the histogram bars
    bars = plt.bar(range_labels, range_counts, color=colors, alpha=0.7, edgecolor='black')

    # Customize the plot
    plt.title('SNR Improvement Distribution\n(Positive values = Better denoising performance)',
              fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('SNR Improvement Range (dB)', fontweight='bold')
    plt.ylabel('Number of Audio Files', fontweight='bold')
    plt.xticks(rotation=0)
    plt.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bar, count in zip(bars, range_counts):
        if count > 0:
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    str(count), ha='center', va='bottom', fontweight='bold')

    # Add total count annotation
    total_files = len(valid_scores)
    plt.text(0.02, 0.98, f'Total Files: {total_files}', transform=plt.gca().transAxes,
             fontsize=12, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.tight_layout()

    # Save the plot
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"snr_distribution_{timestamp}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✓ SNR distribution chart saved as {filename}")

    plt.close()

def create_individual_bar_charts(evaluation_history: List[dict]) -> None:
    """
    Create individual bar chart PNG files for each evaluation metric.

    Args:
        evaluation_history: List of evaluation records
    """
    if not evaluation_history:
        print("✗ No evaluation history available for visualization")
        return

    print("Creating individual bar charts...")

    # Extract data for plotting
    evaluation_names = []
    pesq_scores = []
    stoi_scores = []
    snr_scores = []

    for eval_record in evaluation_history:
        evaluation_names.append(eval_record['evaluation_name'].remove_suffix('_results'))
        results = eval_record['results']

        # Get improvement scores (the main improvement metric)
        pesq_scores.append(results['improvement']['pesq'])
        stoi_scores.append(results['improvement']['stoi'])
        snr_scores.append(results['improvement']['snr_db'])

    # Create individual charts
    create_pesq_bar_chart(evaluation_names, pesq_scores)
    create_stoi_bar_chart(evaluation_names, stoi_scores)
    create_snr_bar_chart(evaluation_names, snr_scores)

def create_comparative_charts(all_method_stats: Dict) -> None:
    """
    Create comparative charts for all denoising methods.

    Args:
        all_method_stats: Dictionary containing statistics for all methods
    """
    if not all_method_stats:
        print("✗ No method statistics available for comparative visualization")
        return

    print("Creating comparative charts...")

    # Extract data for plotting
    method_names = []
    pesq_means = []
    stoi_means = []
    snr_means = []
    pesq_stds = []
    stoi_stds = []
    snr_stds = []

    for method_name, stats in all_method_stats.items():
        if 'summary' in stats:
            method_names.append(method_name)
            pesq_means.append(stats['summary']['pesq']['mean'])
            stoi_means.append(stats['summary']['stoi']['mean'])
            snr_means.append(stats['summary']['snr']['mean'])
            pesq_stds.append(stats['summary']['pesq']['std'])
            stoi_stds.append(stats['summary']['stoi']['std'])
            snr_stds.append(stats['summary']['snr']['std'])

    if not method_names:
        print("✗ No valid method statistics available")
        return

    # Create comparative bar charts
    create_comparative_bar_chart(method_names, pesq_means, pesq_stds, 'PESQ', 'PESQ Improvement Comparison')
    create_comparative_bar_chart(method_names, stoi_means, stoi_stds, 'STOI', 'STOI Improvement Comparison')
    create_comparative_bar_chart(method_names, snr_means, snr_stds, 'SNR', 'SNR Improvement Comparison')

    # Create combined comparison chart
    create_combined_comparison_chart(method_names, pesq_means, stoi_means, snr_means)

def create_comparative_bar_chart(method_names: List[str], means: List[float], stds: List[float],
                                metric_name: str, title: str) -> None:
    """
    Create a comparative bar chart for a specific metric.

    Args:
        method_names: List of method names
        means: List of mean values
        stds: List of standard deviation values
        metric_name: Name of the metric
        title: Chart title
    """
    plt.figure(figsize=(14, 8))

    # Create bars with error bars
    x_pos = np.arange(len(method_names))
    bars = plt.bar(x_pos, means, yerr=stds, capsize=5, alpha=0.7,
                   color='skyblue', edgecolor='navy', linewidth=1)

    # Customize the plot
    plt.title(title, fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Denoising Method', fontweight='bold')
    plt.ylabel(f'{metric_name} Improvement', fontweight='bold')
    plt.xticks(x_pos, method_names, rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bar, mean_val, std_val in zip(bars, means, stds):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + std_val + 0.01,
                f'{mean_val:.4f}', ha='center', va='bottom', fontweight='bold')

    plt.tight_layout()

    # Save the plot
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{metric_name.lower()}_comparison_{timestamp}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✓ {metric_name} comparison chart saved as {filename}")

    plt.close()

def create_combined_comparison_chart(method_names: List[str], pesq_means: List[float],
                                   stoi_means: List[float], snr_means: List[float]) -> None:
    """
    Create a combined comparison chart showing all metrics for all methods.

    Args:
        method_names: List of method names
        pesq_means: List of PESQ mean values
        stoi_means: List of STOI mean values
        snr_means: List of SNR mean values
    """
    plt.figure(figsize=(16, 10))

    # Set up the data for grouped bar chart
    x_pos = np.arange(len(method_names))
    width = 0.25

    # Create grouped bars
    bars1 = plt.bar(x_pos - width, pesq_means, width, label='PESQ', alpha=0.8, color='red')
    bars2 = plt.bar(x_pos, stoi_means, width, label='STOI', alpha=0.8, color='green')
    bars3 = plt.bar(x_pos + width, snr_means, width, label='SNR', alpha=0.8, color='blue')

    # Customize the plot
    plt.title('Multi-Metric Denoising Performance Comparison', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Denoising Method', fontweight='bold')
    plt.ylabel('Improvement Score', fontweight='bold')
    plt.xticks(x_pos, method_names, rotation=45, ha='right')
    plt.legend()
    plt.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bars, values in [(bars1, pesq_means), (bars2, stoi_means), (bars3, snr_means)]:
        for bar, value in zip(bars, values):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                    f'{value:.3f}', ha='center', va='bottom', fontweight='bold', fontsize=8)

    plt.tight_layout()

    # Save the plot
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"combined_comparison_{timestamp}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✓ Combined comparison chart saved as {filename}")

    plt.close()

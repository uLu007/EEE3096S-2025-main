#!/usr/bin/env python3
"""
Generate Lookup Tables (LUTs) for Practical 4 - Embedded Systems
This script generates LUTs for basic waveforms and sound waveforms
"""

import numpy as np
import matplotlib.pyplot as plt
import wave
import struct

def generate_basic_waveforms(n_samples=128):
    """
    Generate LUTs for basic waveforms: sinusoid, sawtooth, and triangular
    Values range from 0 to 4095 (12-bit resolution)
    """
    # Create time array for one complete cycle
    t = np.linspace(0, 2*np.pi, n_samples, endpoint=False)
    
    # Generate sinusoid (sine wave)
    sin_wave = np.sin(t)
    sin_lut = ((sin_wave + 1) / 2 * 4095).astype(int)
    
    # Generate sawtooth wave
    saw_wave = 2 * (t / (2*np.pi)) - 1  # Range from -1 to 1
    saw_lut = ((saw_wave + 1) / 2 * 4095).astype(int)
    
    # Generate triangular wave
    triangle_wave = 2 * np.abs(2 * (t / (2*np.pi) - np.floor(t / (2*np.pi) + 0.5))) - 1
    triangle_lut = ((triangle_wave + 1) / 2 * 4095).astype(int)
    
    return sin_lut, saw_lut, triangle_lut

def plot_basic_waveforms(sin_lut, saw_lut, triangle_lut):
    """
    Plot the basic waveforms to verify correct shapes
    """
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))
    
    # Plot sinusoid
    axes[0].plot(sin_lut, 'b-', linewidth=2)
    axes[0].set_title('Sinusoid LUT (128 samples)')
    axes[0].set_ylabel('Value (0-4095)')
    axes[0].grid(True)
    axes[0].set_ylim(0, 4095)
    
    # Plot sawtooth
    axes[1].plot(saw_lut, 'r-', linewidth=2)
    axes[1].set_title('Sawtooth LUT (128 samples)')
    axes[1].set_ylabel('Value (0-4095)')
    axes[1].grid(True)
    axes[1].set_ylim(0, 4095)
    
    # Plot triangular
    axes[2].plot(triangle_lut, 'g-', linewidth=2)
    axes[2].set_title('Triangular LUT (128 samples)')
    axes[2].set_xlabel('Sample Index')
    axes[2].set_ylabel('Value (0-4095)')
    axes[2].grid(True)
    axes[2].set_ylim(0, 4095)
    
    plt.tight_layout()
    plt.savefig('basic_waveforms.png', dpi=300, bbox_inches='tight')
    plt.show()

def generate_c_lut_array(lut_values, lut_name, samples_per_line=8):
    """
    Generate C array format for LUT values
    """
    c_array = f"uint32_t {lut_name}[{len(lut_values)}] = {{\n"
    
    for i in range(0, len(lut_values), samples_per_line):
        line_values = lut_values[i:i+samples_per_line]
        c_array += "    " + ", ".join(f"{val:4d}" for val in line_values)
        if i + samples_per_line < len(lut_values):
            c_array += ","
        c_array += "\n"
    
    c_array += "};"
    return c_array

def process_wav_file(filename, n_samples=128):
    """
    Process a WAV file and extract samples for LUT generation
    """
    try:
        with wave.open(filename, 'rb') as wav_file:
            # Get audio parameters
            frames = wav_file.getnframes()
            sample_rate = wav_file.getframerate()
            channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            
            print(f"WAV file info: {frames} frames, {sample_rate} Hz, {channels} channels, {sample_width} bytes/sample")
            
            # Read audio data
            audio_data = wav_file.readframes(frames)
            
            # Convert bytes to samples based on sample width
            if sample_width == 1:
                samples = struct.unpack(f'{frames}B', audio_data)
            elif sample_width == 2:
                samples = struct.unpack(f'{frames * channels}h', audio_data)
            elif sample_width == 4:
                samples = struct.unpack(f'{frames * channels}i', audio_data)
            else:
                raise ValueError(f"Unsupported sample width: {sample_width}")
            
            # Take only first channel if stereo
            if channels > 1:
                samples = samples[::channels]
            
            # Normalize to 0-4095 range
            max_val = max(samples)
            min_val = min(samples)
            normalized_samples = [(s - min_val) / (max_val - min_val) * 4095 for s in samples]
            
            # Downsample to n_samples if needed
            if len(normalized_samples) > n_samples:
                step = len(normalized_samples) // n_samples
                lut_values = [int(normalized_samples[i * step]) for i in range(n_samples)]
            else:
                lut_values = [int(s) for s in normalized_samples]
            
            return lut_values, sample_rate
            
    except FileNotFoundError:
        print(f"Warning: {filename} not found. Creating dummy data.")
        # Create dummy data for demonstration
        t = np.linspace(0, 2*np.pi, n_samples, endpoint=False)
        dummy_wave = np.sin(2*t) + 0.5*np.sin(4*t)  # More complex waveform
        lut_values = ((dummy_wave + 1) / 2 * 4095).astype(int)
        return lut_values, 44100

def plot_sound_waveforms(piano_lut, guitar_lut, drum_lut):
    """
    Plot the sound waveforms to verify accuracy
    """
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))
    
    # Plot piano
    axes[0].plot(piano_lut, 'purple', linewidth=2)
    axes[0].set_title('Piano LUT (128 samples)')
    axes[0].set_ylabel('Value (0-4095)')
    axes[0].grid(True)
    axes[0].set_ylim(0, 4095)
    
    # Plot guitar
    axes[1].plot(guitar_lut, 'orange', linewidth=2)
    axes[1].set_title('Guitar LUT (128 samples)')
    axes[1].set_ylabel('Value (0-4095)')
    axes[1].grid(True)
    axes[1].set_ylim(0, 4095)
    
    # Plot drum
    axes[2].plot(drum_lut, 'brown', linewidth=2)
    axes[2].set_title('Drum LUT (128 samples)')
    axes[2].set_xlabel('Sample Index')
    axes[2].set_ylabel('Value (0-4095)')
    axes[2].grid(True)
    axes[2].set_ylim(0, 4095)
    
    plt.tight_layout()
    plt.savefig('sound_waveforms.png', dpi=300, bbox_inches='tight')
    plt.show()

def main():
    print("Generating LUTs for Practical 4 - Embedded Systems")
    print("=" * 50)
    
    # Generate basic waveforms
    print("\n1. Generating basic waveforms...")
    sin_lut, saw_lut, triangle_lut = generate_basic_waveforms(128)
    
    print(f"Sinusoid LUT: {len(sin_lut)} samples, range {min(sin_lut)}-{max(sin_lut)}")
    print(f"Sawtooth LUT: {len(saw_lut)} samples, range {min(saw_lut)}-{max(saw_lut)}")
    print(f"Triangular LUT: {len(triangle_lut)} samples, range {min(triangle_lut)}-{max(triangle_lut)}")
    
    # Plot basic waveforms
    print("\n2. Plotting basic waveforms...")
    plot_basic_waveforms(sin_lut, saw_lut, triangle_lut)
    
    # Generate sound waveforms
    print("\n3. Processing sound waveforms...")
    piano_lut, piano_sr = process_wav_file('piano.wav', 128)
    guitar_lut, guitar_sr = process_wav_file('guitar.wav', 128)
    drum_lut, drum_sr = process_wav_file('drum.wav', 128)
    
    print(f"Piano LUT: {len(piano_lut)} samples, range {min(piano_lut)}-{max(piano_lut)}")
    print(f"Guitar LUT: {len(guitar_lut)} samples, range {min(guitar_lut)}-{max(guitar_lut)}")
    print(f"Drum LUT: {len(drum_lut)} samples, range {min(drum_lut)}-{max(drum_lut)}")
    
    # Plot sound waveforms
    print("\n4. Plotting sound waveforms...")
    plot_sound_waveforms(piano_lut, guitar_lut, drum_lut)
    
    # Generate C code
    print("\n5. Generating C code...")
    
    # Basic waveforms
    sin_c = generate_c_lut_array(sin_lut, "Sin_LUT")
    saw_c = generate_c_lut_array(saw_lut, "Saw_LUT")
    triangle_c = generate_c_lut_array(triangle_lut, "Triangle_LUT")
    
    # Sound waveforms
    piano_c = generate_c_lut_array(piano_lut, "Piano_LUT")
    guitar_c = generate_c_lut_array(guitar_lut, "Guitar_LUT")
    drum_c = generate_c_lut_array(drum_lut, "Drum_LUT")
    
    # Write to file
    with open('generated_luts.c', 'w') as f:
        f.write("// Generated LUTs for Practical 4 - Embedded Systems\n")
        f.write("// Basic Waveforms\n\n")
        f.write(sin_c + "\n\n")
        f.write(saw_c + "\n\n")
        f.write(triangle_c + "\n\n")
        f.write("// Sound Waveforms\n\n")
        f.write(piano_c + "\n\n")
        f.write(guitar_c + "\n\n")
        f.write(drum_c + "\n")
    
    print("\nC code written to 'generated_luts.c'")
    print("Waveform plots saved as 'basic_waveforms.png' and 'sound_waveforms.png'")
    
    # Calculate parameters for Task 2
    print("\n6. Calculating parameters for Task 2...")
    NS = 128  # Number of samples
    TIM2CLK = 16000000  # 16 MHz from .ioc file
    
    # Calculate maximum frequency limit
    # Fsignal = TIM2CLK / (TIM2_Ticks * NS)
    # For minimum TIM2_Ticks = 1, maximum Fsignal = TIM2CLK / NS
    max_fsignal = TIM2CLK / NS
    print(f"NS (Number of samples): {NS}")
    print(f"TIM2CLK: {TIM2CLK} Hz (16 MHz)")
    print(f"Maximum Fsignal limit: {max_fsignal:.2f} Hz")
    print(f"Recommended Fsignal range: 1 Hz to {max_fsignal/10:.2f} Hz (for stable operation)")

if __name__ == "__main__":
    main()

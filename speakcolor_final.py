#!/usr/bin/env python3
"""
SPEAKCOLOR V5.1 FINAL 
================================================================
Author: Jevon Al Salgus - Tugas Akhir Teknik Komputer UNAND
"""

import cv2
import numpy as np
import sys
import platform
import os
import time
from collections import OrderedDict

# Fix encoding untuk Windows
if platform.system() == 'Windows':
    sys.stdout.reconfigure(encoding='utf-8')

# ============================================================================
# PLATFORM DETECTION
# ============================================================================
IS_RASPBERRY_PI = platform.machine().startswith('arm') or platform.machine().startswith('aarch')
print(f"[INFO] Platform: {'Raspberry Pi' if IS_RASPBERRY_PI else 'Windows/Other'}")
print(f"[INFO] Machine: {platform.machine()}")

# ============================================================================
# AUDIO SETUP
# ============================================================================
try:
    import pygame
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    AUDIO_AVAILABLE = True
    print("[OK] Audio: Pygame initialized")
except ImportError:
    AUDIO_AVAILABLE = False
    print("[WARN] Pygame not installed. Audio disabled.")

# Sound path configuration
if IS_RASPBERRY_PI:
    SOUND_PATH = '/home/digikom/jevon/sounds/'
else:
    # Windows: Sesuaikan path ini
    SOUND_PATH = 'E:/Kuliah/Semester 9/TA Stuff/Testing/sounds'

print(f"[INFO] Sound path: {SOUND_PATH}")
print(f"[INFO] Path exists: {os.path.exists(SOUND_PATH)}")

if not os.path.exists(SOUND_PATH):
    print(f"[WARN] Sound folder not found!")
    print(f"       Creating: {SOUND_PATH}")
    try:
        os.makedirs(SOUND_PATH, exist_ok=True)
        print(f"[OK] Folder created")
    except Exception as e:
        print(f"[ERROR] Cannot create folder: {e}")

# ============================================================================
# HSV COLOR RANGES
# ============================================================================

# SPECIAL COLORS - Highest priority, detected first
SPECIAL_COLORS = OrderedDict([
    # Hijau Limau - CALIBRATED (H=48-51, S=75-82, V=180-192 dari kamera)
    ('Hijau Limau', [(np.array([40, 50, 140]), np.array([56, 160, 255]))]),
    
    # Cokelat - CALIBRATED (H=5-9, S=124-142, V=90-95 dari kamera)
    ('Cokelat', [(np.array([0, 80, 60]), np.array([15, 180, 140]))]),
])

# PRIORITY COLORS - Common colors
PRIORITY_COLORS = OrderedDict([
    # Hijau - Starts AFTER Hijau Limau (H > 56)
    ('Hijau', [(np.array([56, 50, 50]), np.array([85, 255, 255]))]),
    
    # Merah - H rendah/tinggi + S tinggi + V TINGGI (>140)
    ('Merah', [(np.array([0, 150, 140]), np.array([8, 255, 255])),
               (np.array([170, 150, 140]), np.array([180, 255, 255]))]),
    
    # Kuning
    ('Kuning', [(np.array([20, 100, 100]), np.array([35, 255, 255]))]),
    
    # Oranye - V > 140 untuk beda dari Cokelat
    ('Oranye', [(np.array([15, 120, 140]), np.array([22, 255, 255]))]),
])

# SECONDARY COLORS
SECONDARY_COLORS = OrderedDict([
    ('Biru', [(np.array([100, 100, 50]), np.array([130, 255, 255]))]),
    
    ('Toska', [(np.array([85, 100, 80]), np.array([100, 255, 255]))]),
    
    ('Ungu', [(np.array([130, 50, 50]), np.array([160, 255, 255]))]),
    
    # Marun - V SANGAT RENDAH (<60)
    ('Marun', [(np.array([0, 80, 20]), np.array([10, 200, 60])),
               (np.array([170, 80, 20]), np.array([180, 200, 60]))]),
    
    ('Hijau Zaitun', [(np.array([35, 40, 40]), np.array([50, 150, 140]))]),
    
    ('Merah Muda', [(np.array([160, 30, 150]), np.array([175, 150, 255]))]),
])

# Combined untuk iterasi dan audio
ALL_COLORS = OrderedDict(
    list(SPECIAL_COLORS.items()) + 
    list(PRIORITY_COLORS.items()) + 
    list(SECONDARY_COLORS.items())
)

# BGR colors untuk visualisasi
colors_bgr = {
    'Merah': (0, 0, 255),
    'Hijau': (0, 255, 0),
    'Biru': (255, 0, 0),
    'Toska': (255, 255, 0),
    'Cokelat': (42, 42, 165),
    'Ungu': (128, 0, 128),
    'Merah Muda': (203, 192, 255),
    'Oranye': (0, 165, 255),
    'Kuning': (0, 255, 255),
    'Hijau Limau': (50, 205, 50),
    'Marun': (0, 0, 128),
    'Hijau Zaitun': (0, 128, 128),
    'Tidak Diketahui': (128, 128, 128),
}

# ============================================================================
# AUDIO FUNCTIONS
# ============================================================================
preloaded_sounds = {}

def preload_wav_sounds():
    """Preload audio files dengan detailed debugging"""
    if not AUDIO_AVAILABLE:
        print("[WARN] Audio not available (pygame not installed)")
        return
    
    print(f"\n[INFO] Scanning audio files in: {SOUND_PATH}")
    print("-" * 60)
    
    loaded = 0
    for color_name in ALL_COLORS.keys():
        filename = f'{color_name.lower().replace(" ", "")}.wav'
        audio_file = os.path.join(SOUND_PATH, filename)
        
        print(f"  Checking: {filename}... ", end='')
        
        if os.path.exists(audio_file):
            try:
                preloaded_sounds[color_name] = pygame.mixer.Sound(audio_file)
                loaded += 1
                print(f"[OK]")
            except pygame.error as e:
                print(f"[ERROR] {e}")
        else:
            print(f"[NOT FOUND]")
    
    print("-" * 60)
    print(f"[SUMMARY] Audio loaded: {loaded}/{len(ALL_COLORS)} files")
    
    if loaded == 0:
        print("\n[WARN] No audio files loaded!")
        print("       Expected files:")
        for color_name in ALL_COLORS.keys():
            filename = f'{color_name.lower().replace(" ", "")}.wav'
            print(f"         - {filename}")
        print(f"       Location: {SOUND_PATH}")
    
    print("")

def speak_wav(color_name):
    """Play color audio"""
    if not AUDIO_AVAILABLE:
        return
    
    sound = preloaded_sounds.get(color_name)
    if sound:
        try:
            pygame.mixer.stop()
            sound.play()
            print(f"[{time.strftime('%H:%M:%S')}] 🔊 Playing: {color_name}")
        except Exception as e:
            print(f"[ERROR] Cannot play {color_name}: {e}")

# ============================================================================
# PREPROCESSING - ADAPTIVE CLAHE
# ============================================================================
def adaptive_clahe(frame):
    """
    Adaptive CLAHE dengan gamma correction
    """
    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    mean_l = np.mean(l)
    clip_limit = 2.5 if mean_l < 100 else 2.0
    
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(8, 8))
    l = clahe.apply(l)
    bgr = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
    
    mean_brightness = np.mean(bgr)
    if mean_brightness > 180:
        gamma = 0.75
    elif mean_brightness < 70:
        gamma = 1.3
    else:
        gamma = 1.0
    
    if gamma != 1.0:
        inv_gamma = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in range(256)]).astype("uint8")
        bgr = cv2.LUT(bgr, table)
    
    return bgr

# ============================================================================
# MULTI-STAGE COLOR DETECTION
# ============================================================================
def detect_color(hsv_tile):
    """
    V5.1 Multi-stage detection:
    - Stage 0: Low saturation check (Merah Muda)
    - Stage 1: SPECIAL colors (Hijau Limau, Cokelat) - HIGHEST PRIORITY
    - Stage 2: PRIORITY colors
    - Stage 3: SECONDARY colors
    
    Returns:
        color_name: Nama warna
        confidence: Persentase pixel (0-100%)
        stage: Stage yang mendeteksi (0-3)
    """
    tile_pixels = hsv_tile.shape[0] * hsv_tile.shape[1]
    if tile_pixels == 0:
        return None, 0, -1
    
    # STAGE 0: Low saturation check
    mean_sat = np.mean(hsv_tile[:, :, 1])
    if mean_sat < 60:
        mean_val = np.mean(hsv_tile[:, :, 2])
        if mean_val > 180:
            # Check for Merah Muda (pink)
            mask = cv2.inRange(hsv_tile, np.array([160, 20, 150]), np.array([175, 100, 255]))
            conf = (np.count_nonzero(mask) / tile_pixels) * 100
            if conf > 15:
                return 'Merah Muda', conf, 0
        return None, 0, 0
    
    best_color = None
    best_conf = 0
    best_stage = -1
    
    # STAGE 1: SPECIAL colors (highest priority)
    for color_name, hsv_ranges in SPECIAL_COLORS.items():
        mask = None
        for lower, upper in hsv_ranges:
            temp = cv2.inRange(hsv_tile, lower, upper)
            mask = temp if mask is None else cv2.bitwise_or(mask, temp)
        
        conf = (np.count_nonzero(mask) / tile_pixels) * 100
        if conf > best_conf:
            best_conf = conf
            best_color = color_name
            best_stage = 1
    
    # Return early if SPECIAL color found with good confidence
    if best_conf > 25:
        return best_color, best_conf, best_stage
    
    # STAGE 2: PRIORITY colors
    for color_name, hsv_ranges in PRIORITY_COLORS.items():
        mask = None
        for lower, upper in hsv_ranges:
            temp = cv2.inRange(hsv_tile, lower, upper)
            mask = temp if mask is None else cv2.bitwise_or(mask, temp)
        
        conf = (np.count_nonzero(mask) / tile_pixels) * 100
        if conf > best_conf:
            best_conf = conf
            best_color = color_name
            best_stage = 2
    
    # Return early if PRIORITY color found with good confidence
    if best_conf > 30:
        return best_color, best_conf, best_stage
    
    # STAGE 3: SECONDARY colors
    for color_name, hsv_ranges in SECONDARY_COLORS.items():
        mask = None
        for lower, upper in hsv_ranges:
            temp = cv2.inRange(hsv_tile, lower, upper)
            mask = temp if mask is None else cv2.bitwise_or(mask, temp)
        
        conf = (np.count_nonzero(mask) / tile_pixels) * 100
        if conf > best_conf:
            best_conf = conf
            best_color = color_name
            best_stage = 3
    
    return best_color, best_conf, best_stage

# ============================================================================
# GRID ANALYSIS
# ============================================================================
def analyze_grid(frame, grid_size=8):
    """
    Bagi frame jadi grid dan deteksi warna per tile
    
    Returns:
        grid_results: 2D array of (color_name, confidence, stage)
        overall_winner: (color_name, total_score)
        color_scores: dict of total scores per color
        processed: preprocessed frame
    """
    processed = adaptive_clahe(frame)
    hsv = cv2.cvtColor(processed, cv2.COLOR_BGR2HSV)
    
    h, w = hsv.shape[:2]
    tile_h = h // grid_size
    tile_w = w // grid_size
    
    grid_results = []
    color_scores = {color: 0 for color in ALL_COLORS.keys()}
    
    # Stage weights
    stage_weights = {
        0: 1.2,   # Low sat special
        1: 2.5,   # SPECIAL colors (highest)
        2: 1.5,   # PRIORITY colors
        3: 1.0,   # SECONDARY colors
    }
    
    for row in range(grid_size):
        row_results = []
        for col in range(grid_size):
            y_start = row * tile_h
            y_end = (row + 1) * tile_h
            x_start = col * tile_w
            x_end = (col + 1) * tile_w
            
            tile = hsv[y_start:y_end, x_start:x_end]
            
            color_name, confidence, stage = detect_color(tile)
            row_results.append((color_name, confidence, stage))
            
            if color_name and stage >= 0:
                weight = stage_weights.get(stage, 1.0)
                color_scores[color_name] += confidence * weight
        
        grid_results.append(row_results)
    
    # Overall winner
    if max(color_scores.values()) > 0:
        overall_winner = max(color_scores.items(), key=lambda x: x[1])
    else:
        overall_winner = ("Tidak Diketahui", 0)
    
    return grid_results, overall_winner, color_scores, processed

# ============================================================================
# VISUALIZATION
# ============================================================================
def visualize_grid(frame, grid_results, overall_winner, color_scores, grid_size=8):
    """Visualisasi grid dengan confidence + ranking + stage indicator"""
    h, w = frame.shape[:2]
    tile_h = h // grid_size
    tile_w = w // grid_size
    
    overlay = frame.copy()
    
    # Stage labels
    stage_labels = {0: "LS", 1: "SP", 2: "PR", 3: "SC"}
    
    # Draw tiles
    for row in range(grid_size):
        for col in range(grid_size):
            color_name, confidence, stage = grid_results[row][col]
            
            y_start = row * tile_h
            y_end = (row + 1) * tile_h
            x_start = col * tile_w
            x_end = (col + 1) * tile_w
            
            color_bgr = colors_bgr.get(color_name, (128, 128, 128))
            
            # Border thickness based on confidence
            thickness = 1 if confidence < 30 else 2 if confidence < 60 else 3
            cv2.rectangle(overlay, (x_start, y_start), (x_end, y_end), color_bgr, thickness)
            
            # Text confidence + stage
            if confidence > 10:
                stage_text = stage_labels.get(stage, "")
                text = f"{confidence:.0f}%"
                
                text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.3, 1)[0]
                text_x = x_start + (tile_w - text_size[0]) // 2
                text_y = y_start + (tile_h + text_size[1]) // 2
                
                # Background
                cv2.rectangle(overlay, 
                             (text_x - 2, text_y - text_size[1] - 2),
                             (text_x + text_size[0] + 2, text_y + 2),
                             (0, 0, 0), -1)
                
                cv2.putText(overlay, text, (text_x, text_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, color_bgr, 1)
                
                # Stage indicator (small)
                if stage_text:
                    cv2.putText(overlay, stage_text, (x_start + 2, y_start + 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.25, (255, 255, 0), 1)
    
    # Blend
    alpha = 0.6
    result = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)
    
    # Info panel
    panel_h = 200
    panel = np.zeros((panel_h, w, 3), dtype=np.uint8)
    panel[:] = (30, 30, 30)
    
    y = 25
    cv2.putText(panel, "SPEAKCOLOR", (10, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    
    y += 30
    cv2.putText(panel, "OVERALL WINNER:", (10, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    y += 25
    winner_color, winner_score = overall_winner
    winner_bgr = colors_bgr.get(winner_color, (255, 255, 255))
    winner_text = f"{winner_color}: {winner_score:.1f}%"
    cv2.putText(panel, winner_text, (10, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.9, winner_bgr, 2)
    
    # Color preview box
    cv2.rectangle(panel, (w-70, 10), (w-10, 60), winner_bgr, -1)
    cv2.rectangle(panel, (w-70, 10), (w-10, 60), (255, 255, 255), 2)
    
    # Top 5 ranking
    y += 25
    cv2.putText(panel, "TOP 5 COLORS:", (10, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
    
    sorted_colors = sorted(color_scores.items(), key=lambda x: x[1], reverse=True)[:5]
    
    y += 18
    for i, (color, score) in enumerate(sorted_colors):
        if score > 0:
            rank_text = f"{i+1}. {color}: {score:.1f}%"
            cv2.putText(panel, rank_text, (15, y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.38, colors_bgr.get(color, (255,255,255)), 1)
            y += 16
    
    # Legend
    y += 5
    cv2.line(panel, (10, y), (w-10, y), (100, 100, 100), 1)
    y += 15
    cv2.putText(panel, "SP=Special(2.5x) | PR=Priority(1.5x) | SC=Secondary(1x) | LS=LowSat", (10, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.32, (150, 150, 150), 1)
    
    final = np.vstack([result, panel])
    
    return final

# ============================================================================
# MAIN
# ============================================================================
def main():
    print("="*70)
    print("SPEAKCOLOR")
    print("="*70)
    print("  'g' - Toggle grid size (4x4 vs 8x8)")
    print("  'a' - Toggle audio speech")
    print("  's' - Save screenshot")
    print("  'q' - Quit")
    print("="*70 + "\n")
    
    # Preload audio
    preload_wav_sounds()
    
    # Camera setup
    if IS_RASPBERRY_PI:
        print("[INFO] Opening camera with V4L2 backend (Raspberry Pi)...")
        cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
    else:
        print("[INFO] Opening camera with default backend (Windows)...")
        cap = cv2.VideoCapture(0)
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    if not cap.isOpened():
        print("[ERROR] Tidak bisa buka webcam!")
        print("        Cek kabel USB atau permission kamera")
        return
    
    print("[OK] Webcam berhasil dibuka")
    print("-" * 70)
    
    # State variables
    grid_size = 8
    audio_enabled = True
    last_color = None
    last_time = 0
    speech_delay = 1.5  # Delay antar speech (detik)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("[WARN] Frame capture failed, retrying...")
            continue
        
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]
        
        # ROI (center 60%)
        cx, cy = int(w * 0.2), int(h * 0.2)
        cw, ch = int(w * 0.6), int(h * 0.6)
        crop = frame[cy:cy+ch, cx:cx+cw]
        
        # Analyze
        grid_results, overall_winner, color_scores, processed = analyze_grid(crop, grid_size=grid_size)
        
        # Visualize
        vis = visualize_grid(processed, grid_results, overall_winner, color_scores, grid_size=grid_size)
        
        # Audio speech
        winner_color, winner_score = overall_winner
        now = time.time()
        
        # Speech conditions:
        # 1. Audio enabled
        # 2. Score > 200% (confident detection)
        # 3. Different color from previous OR same color after longer delay
        # 4. Delay passed
        if audio_enabled and winner_score > 200:
            if winner_color != last_color and now - last_time > speech_delay:
                speak_wav(winner_color)
                last_color = winner_color
                last_time = now
            elif winner_color == last_color and now - last_time > speech_delay * 3:
                # Repeat same color after 3x delay
                speak_wav(winner_color)
                last_time = now
        
        # Control info bar
        info = np.zeros((50, vis.shape[1], 3), dtype=np.uint8)
        info[:] = (50, 50, 50)
        
        status_text = f"Grid: {grid_size}x{grid_size} | Audio: {'ON' if audio_enabled else 'OFF'}"
        cv2.putText(info, status_text, (10, 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(info, "Keys: g=Grid, a=Audio, s=Save, q=Quit", (10, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.45, (150, 150, 150), 1)
        
        vis = np.vstack([vis, info])
        
        # Main camera frame with ROI
        cv2.rectangle(frame, (cx, cy), (cx+cw, cy+ch), (0, 255, 0), 2)
        cv2.putText(frame, f"Deteksi: {winner_color}", (cx, cy-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Show windows
        cv2.imshow("Main Camera", frame)
        cv2.imshow("SpeakColor - Grid Analysis", vis)
        
        # Keyboard input
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('g'):
            grid_size = 4 if grid_size == 8 else 8
            print(f"\n[INFO] Grid size: {grid_size}x{grid_size} ({grid_size*grid_size} tiles)")
        elif key == ord('a'):
            audio_enabled = not audio_enabled
            status = "ON" if audio_enabled else "OFF"
            print(f"\n[INFO] Audio: {status}")
        elif key == ord('s'):
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"speakcolor_{timestamp}_{winner_color}.jpg"
            cv2.imwrite(filename, vis)
            print(f"\n[OK] Screenshot saved: {filename}")
            print(f"     Winner: {winner_color} ({winner_score:.1f}%)")
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    if AUDIO_AVAILABLE:
        pygame.mixer.quit()
    print("\n[INFO] Program terminated")

if __name__ == "__main__":
    main()

"""
Utility functions for the turret system
Helper functions used across multiple modules
"""

import cv2
import math
import time
from datetime import datetime


def calculate_distance_2d(point1, point2):
    """
    Calculate Euclidean distance between two points
    
    Args:
        point1: (x1, y1) tuple
        point2: (x2, y2) tuple
        
    Returns:
        Distance in pixels
    """
    return math.sqrt((point2[0] - point1[0])**2 + (point2[1] - point1[1])**2)


def calculate_center(bbox):
    """
    Calculate center point of bounding box
    
    Args:
        bbox: (x1, y1, x2, y2) bounding box
        
    Returns:
        (center_x, center_y) tuple
    """
    x1, y1, x2, y2 = bbox
    center_x = (x1 + x2) / 2
    center_y = (y1 + y2) / 2
    return (center_x, center_y)


def draw_crosshair(frame, x, y, color=(0, 255, 0), size=20, thickness=2):
    """
    Draw a crosshair at specified position
    
    Args:
        frame: OpenCV image
        x, y: Center coordinates
        color: RGB color tuple
        size: Size of crosshair in pixels
        thickness: Line thickness
    """
    x, y = int(x), int(y)
    
    # Draw horizontal line
    cv2.line(frame, (x - size, y), (x + size, y), color, thickness)
    # Draw vertical line
    cv2.line(frame, (x, y - size), (x, y + size), color, thickness)
    # Draw center circle
    cv2.circle(frame, (x, y), 3, color, -1)


def draw_track_trail(frame, positions, color=(255, 0, 0), thickness=2):
    """
    Draw trail showing target's path
    
    Args:
        frame: OpenCV image
        positions: List of (x, y) coordinates
        color: RGB color tuple
        thickness: Line thickness
    """
    if len(positions) < 2:
        return
    
    # Draw lines connecting consecutive positions
    for i in range(len(positions) - 1):
        pt1 = (int(positions[i][0]), int(positions[i][1]))
        pt2 = (int(positions[i+1][0]), int(positions[i+1][1]))
        cv2.line(frame, pt1, pt2, color, thickness)
    
    # Draw circles at each position
    for pos in positions:
        cv2.circle(frame, (int(pos[0]), int(pos[1])), 2, color, -1)


def log_event(message, log_file='turret_log.txt'):
    """
    Log event with timestamp
    
    Args:
        message: Message to log
        log_file: Path to log file
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_message = f"[{timestamp}] {message}\n"
    
    try:
        with open(log_file, 'a') as f:
            f.write(log_message)
    except Exception as e:
        print(f"Failed to write to log: {e}")


def calculate_fps(start_time, frame_count):
    """
    Calculate frames per second
    
    Args:
        start_time: Time when counting started
        frame_count: Number of frames processed
        
    Returns:
        FPS as float
    """
    elapsed_time = time.time() - start_time
    if elapsed_time > 0:
        return frame_count / elapsed_time
    return 0


def put_text_with_background(frame, text, position, font_scale=0.6, 
                             color=(255, 255, 255), bg_color=(0, 0, 0),
                             thickness=1, padding=5):
    """
    Draw text with background rectangle for better visibility
    
    Args:
        frame: OpenCV image
        text: Text to draw
        position: (x, y) coordinates
        font_scale: Size of font
        color: Text color
        bg_color: Background color
        thickness: Text thickness
        padding: Padding around text
    """
    x, y = position
    font = cv2.FONT_HERSHEY_SIMPLEX
    
    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, font_scale, thickness
    )
    
    # Draw background rectangle
    cv2.rectangle(
        frame,
        (x - padding, y - text_height - padding),
        (x + text_width + padding, y + baseline + padding),
        bg_color,
        -1
    )
    
    # Draw text
    cv2.putText(
        frame, text, (x, y),
        font, font_scale, color, thickness
    )


def format_angle(angle):
    """
    Format angle for display
    
    Args:
        angle: Angle in degrees
        
    Returns:
        Formatted string
    """
    return f"{angle:+.1f}°"


def is_point_in_rect(point, rect):
    """
    Check if point is inside rectangle
    
    Args:
        point: (x, y) tuple
        rect: (x1, y1, x2, y2) rectangle
        
    Returns:
        bool: True if point is inside
    """
    x, y = point
    x1, y1, x2, y2 = rect
    return x1 <= x <= x2 and y1 <= y <= y2


def calculate_bbox_area(bbox):
    """
    Calculate area of bounding box
    
    Args:
        bbox: (x1, y1, x2, y2) tuple
        
    Returns:
        Area in pixels
    """
    x1, y1, x2, y2 = bbox
    return (x2 - x1) * (y2 - y1)


def interpolate(value1, value2, factor):
    """
    Linear interpolation between two values
    
    Args:
        value1: Start value
        value2: End value
        factor: Interpolation factor (0-1)
        
    Returns:
        Interpolated value
    """
    return value1 * (1 - factor) + value2 * factor

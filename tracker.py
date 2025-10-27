"""
Target Tracking Module - STEP 3
Tracks detected objects across frames and predicts their movement
"""

import numpy as np
from collections import deque
import math


class TargetTracker:
    """
    Tracks detected targets across multiple frames
    """
    
    def __init__(self, max_history=30, max_distance=100, track_timeout=15):
        """
        Initialize the tracker
        
        Args:
            max_history: Maximum number of positions to store per target
            max_distance: Maximum distance for matching detections to existing tracks
            track_timeout: Number of frames before removing inactive track
        """
        self.max_history = max_history
        self.max_distance = max_distance
        self.track_timeout = track_timeout
        self.next_id = 0
        self.tracks = {}  # Dictionary of track_id -> track_info
        self.frame_count = 0
    
    def update(self, detections):
        """
        Update tracker with new detections from current frame
        
        Args:
            detections: List of detections from ObjectDetector
            
        Returns:
            Dictionary of active tracks with IDs and information
        """
        self.frame_count += 1
        
        # Get centers of current detections
        detection_centers = []
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2
            detection_centers.append((center_x, center_y))
        
        # Match detections to existing tracks
        matched_tracks = set()
        matched_detections = set()
        
        for track_id, track in self.tracks.items():
            if len(detection_centers) == 0:
                break
            
            # Get last known position
            last_pos = track['positions'][-1]
            
            # Find closest detection
            min_distance = float('inf')
            closest_idx = -1
            
            for idx, det_center in enumerate(detection_centers):
                if idx in matched_detections:
                    continue
                
                distance = math.sqrt(
                    (det_center[0] - last_pos[0])**2 + 
                    (det_center[1] - last_pos[1])**2
                )
                
                if distance < min_distance and distance < self.max_distance:
                    min_distance = distance
                    closest_idx = idx
            
            # Update track if match found
            if closest_idx >= 0:
                matched_tracks.add(track_id)
                matched_detections.add(closest_idx)
                
                # Update track information
                track['positions'].append(detection_centers[closest_idx])
                if len(track['positions']) > self.max_history:
                    track['positions'].popleft()
                
                track['bbox'] = detections[closest_idx]['bbox']
                track['class_name'] = detections[closest_idx]['class_name']
                track['confidence'] = detections[closest_idx]['confidence']
                track['last_updated'] = self.frame_count
                track['age'] += 1
        
        # Create new tracks for unmatched detections
        for idx, det in enumerate(detections):
            if idx not in matched_detections:
                center = detection_centers[idx]
                self.tracks[self.next_id] = {
                    'positions': deque([center], maxlen=self.max_history),
                    'bbox': det['bbox'],
                    'class_name': det['class_name'],
                    'confidence': det['confidence'],
                    'last_updated': self.frame_count,
                    'age': 1
                }
                self.next_id += 1
        
        # Remove stale tracks
        tracks_to_remove = []
        for track_id, track in self.tracks.items():
            if self.frame_count - track['last_updated'] > self.track_timeout:
                tracks_to_remove.append(track_id)
        
        for track_id in tracks_to_remove:
            del self.tracks[track_id]
        
        return self.tracks
    
    def get_target_velocity(self, track_id):
        """
        Calculate velocity of a tracked target
        
        Args:
            track_id: ID of the track
            
        Returns:
            (vx, vy): Velocity in pixels per frame
        """
        if track_id not in self.tracks:
            return (0, 0)
        
        positions = self.tracks[track_id]['positions']
        
        if len(positions) < 2:
            return (0, 0)
        
        # Calculate velocity from last few positions
        num_samples = min(5, len(positions))
        vx_sum = 0
        vy_sum = 0
        
        for i in range(len(positions) - num_samples, len(positions) - 1):
            vx_sum += positions[i+1][0] - positions[i][0]
            vy_sum += positions[i+1][1] - positions[i][1]
        
        vx = vx_sum / (num_samples - 1)
        vy = vy_sum / (num_samples - 1)
        
        return (vx, vy)
    
    def predict_position(self, track_id, frames_ahead=5):
        """
        Predict future position of target
        
        Args:
            track_id: ID of the track
            frames_ahead: Number of frames to predict ahead
            
        Returns:
            (predicted_x, predicted_y): Predicted position
        """
        if track_id not in self.tracks:
            return None
        
        positions = self.tracks[track_id]['positions']
        if len(positions) == 0:
            return None
        
        current_pos = positions[-1]
        velocity = self.get_target_velocity(track_id)
        
        # Linear extrapolation
        predicted_x = current_pos[0] + velocity[0] * frames_ahead
        predicted_y = current_pos[1] + velocity[1] * frames_ahead
        
        return (predicted_x, predicted_y)
    
    def get_track_info(self, track_id):
        """
        Get complete information about a track
        
        Returns:
            Dictionary with position, velocity, class, confidence, age
        """
        if track_id not in self.tracks:
            return None
        
        track = self.tracks[track_id]
        velocity = self.get_target_velocity(track_id)
        
        return {
            'track_id': track_id,
            'position': track['positions'][-1] if len(track['positions']) > 0 else None,
            'bbox': track['bbox'],
            'velocity': velocity,
            'class_name': track['class_name'],
            'confidence': track['confidence'],
            'age': track['age'],
            'positions': list(track['positions'])
        }

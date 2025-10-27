"""
Threat Analysis Module - STEP 4
Prioritizes targets based on threat level
"""

import math
import config


class ThreatAnalyzer:
    """
    Analyzes and prioritizes targets based on multiple factors
    """
    
    def __init__(self, frame_width=640, frame_height=480):
        """
        Initialize threat analyzer
        
        Args:
            frame_width: Width of camera frame
            frame_height: Height of camera frame
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.center_x = frame_width / 2
        self.center_y = frame_height / 2
        
        # Threat type priorities from config
        self.type_priorities = config.TYPE_PRIORITIES
        self.threat_weights = config.THREAT_WEIGHTS
        self.no_fire_zones = config.NO_FIRE_ZONES
    
    def calculate_threat_score(self, track_info):
        """
        Calculate threat score for a single target
        
        Args:
            track_info: Dictionary with target information (position, velocity, class, etc.)
            
        Returns:
            float: Threat score (higher = more dangerous)
        """
        if not track_info or not track_info.get('position'):
            return 0
        
        # Get position
        x, y = track_info['position']
        
        # Calculate distance from center (closer to center = higher threat)
        distance_from_center = math.sqrt(
            (x - self.center_x)**2 + (y - self.center_y)**2
        )
        max_distance = math.sqrt(self.center_x**2 + self.center_y**2)
        distance_score = 1.0 - (distance_from_center / max_distance)
        
        # Calculate speed (faster = higher threat)
        velocity = track_info.get('velocity', (0, 0))
        speed = math.sqrt(velocity[0]**2 + velocity[1]**2)
        # Normalize speed (assume max speed of 50 pixels/frame)
        speed_score = min(speed / 50.0, 1.0)
        
        # Get type-based priority
        class_name = track_info.get('class_name', 'unknown')
        type_score = self.type_priorities.get(class_name, 50) / 100.0
        
        # Calculate direction score (approaching = higher threat)
        direction_score = 0.5  # Default neutral
        if speed > 1:  # Only if moving significantly
            # Calculate if moving towards center
            dx = self.center_x - x
            dy = self.center_y - y
            
            # Dot product to determine direction
            dot_product = velocity[0] * dx + velocity[1] * dy
            if dot_product > 0:
                direction_score = 1.0  # Approaching
            else:
                direction_score = 0.2  # Moving away
        
        # Combine scores with weights
        total_score = (
            distance_score * self.threat_weights['distance'] +
            speed_score * self.threat_weights['speed'] +
            type_score * self.threat_weights['type']
        ) * direction_score
        
        return total_score
    
    def select_target(self, tracks):
        """
        Select highest priority target from active tracks
        
        Args:
            tracks: Dictionary of active tracks from TargetTracker
            
        Returns:
            track_id of selected target, or None if no valid targets
        """
        if not tracks:
            return None
        
        best_track_id = None
        best_score = -1
        
        for track_id, track_info in tracks.items():
            # Check if in no-fire zone
            position = track_info.get('position')
            if position and self.is_in_no_fire_zone(position):
                continue
            
            # Calculate threat score
            score = self.calculate_threat_score(track_info)
            
            if score > best_score:
                best_score = score
                best_track_id = track_id
        
        return best_track_id
    
    def is_in_no_fire_zone(self, position):
        """
        Check if position is in a no-fire zone
        
        Args:
            position: (x, y) coordinates
            
        Returns:
            bool: True if in no-fire zone
        """
        x, y = position
        
        # Check configured no-fire zones
        for zone in self.no_fire_zones:
            x1, y1, x2, y2 = zone
            if x1 <= x <= x2 and y1 <= y <= y2:
                return True
        
        # Default edge zones (10% border)
        edge_margin = 0.1
        if (x < self.frame_width * edge_margin or 
            x > self.frame_width * (1 - edge_margin) or
            y < self.frame_height * edge_margin or 
            y > self.frame_height * (1 - edge_margin)):
            return False  # Allow edge targets (they're entering the view)
        
        return False
    
    def estimate_distance(self, bbox_width, bbox_height, object_class):
        """
        Estimate real-world distance to target based on bounding box size
        
        Args:
            bbox_width: Width of bounding box in pixels
            bbox_height: Height of bounding box in pixels
            object_class: Type of object (for known sizes)
            
        Returns:
            Estimated distance in meters (approximate)
        """
        # Known approximate sizes in meters
        known_sizes = {
            'drone': 0.5,      # Small consumer drone
            'bird': 0.3,       # Average bird
            'airplane': 10.0,  # Small aircraft
            'helicopter': 5.0,
            'balloon': 1.0,
            'kite': 1.5
        }
        
        # Get known size or use default
        real_size = known_sizes.get(object_class, 1.0)
        
        # Simple distance estimation using pinhole camera model
        # Distance = (Real_Size * Focal_Length) / Pixel_Size
        # Assuming focal length approximately equal to frame width
        focal_length = self.frame_width
        
        # Use the larger dimension for more stable estimate
        pixel_size = max(bbox_width, bbox_height)
        
        if pixel_size > 0:
            estimated_distance = (real_size * focal_length) / pixel_size
            return estimated_distance
        
        return 100.0  # Default far distance

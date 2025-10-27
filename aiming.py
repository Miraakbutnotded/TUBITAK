"""
Aiming System Module - STEP 5
Converts target positions to servo angles and calculates lead
"""

import math
import config


class AimingSystem:
    """
    Calculates aiming angles for the turret
    """
    
    def __init__(self, frame_width=640, frame_height=480, 
                 fov_horizontal=60, fov_vertical=45,
                 yaw_min=-90, yaw_max=90, pitch_min=-20, pitch_max=80):
        """
        Initialize aiming system
        
        Args:
            frame_width: Camera frame width in pixels
            frame_height: Camera frame height in pixels
            fov_horizontal: Horizontal field of view in degrees
            fov_vertical: Vertical field of view in degrees
            yaw_min, yaw_max: Servo angle limits for pan
            pitch_min, pitch_max: Servo angle limits for tilt
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.fov_horizontal = fov_horizontal
        self.fov_vertical = fov_vertical
        
        # Calculate degrees per pixel
        self.deg_per_pixel_x = fov_horizontal / frame_width
        self.deg_per_pixel_y = fov_vertical / frame_height
        
        # Servo limits
        self.yaw_min = yaw_min
        self.yaw_max = yaw_max
        self.pitch_min = pitch_min
        self.pitch_max = pitch_max
        
        # Current angles for smoothing
        self.current_yaw = 0
        self.current_pitch = 0
        
        # Frame center
        self.center_x = frame_width / 2
        self.center_y = frame_height / 2
    
    def pixel_to_angle(self, pixel_x, pixel_y):
        """
        Convert pixel coordinates to servo angles
        
        Args:
            pixel_x: X coordinate in frame
            pixel_y: Y coordinate in frame
            
        Returns:
            (yaw, pitch): Angles in degrees relative to center
        """
        # Calculate offset from center
        offset_x = pixel_x - self.center_x
        offset_y = pixel_y - self.center_y
        
        # Convert to angles
        yaw = offset_x * self.deg_per_pixel_x
        pitch = -offset_y * self.deg_per_pixel_y  # Negative because y increases downward
        
        return (yaw, pitch)
    
    def calculate_lead_angle(self, target_velocity, distance, projectile_speed=50):
        """
        Calculate lead angle to hit moving target
        
        Args:
            target_velocity: (vx, vy) in pixels per frame
            distance: Distance to target in meters
            projectile_speed: Projectile speed in m/s
            
        Returns:
            (lead_yaw, lead_pitch): Additional angles to lead target
        """
        vx, vy = target_velocity
        
        # Convert pixel velocity to angular velocity (degrees per frame)
        angular_vx = vx * self.deg_per_pixel_x
        angular_vy = -vy * self.deg_per_pixel_y
        
        # Estimate time to impact
        if projectile_speed > 0 and distance > 0:
            time_to_impact = distance / projectile_speed
            
            # Assume 30 FPS for frame to time conversion
            fps = 30
            frames_to_impact = time_to_impact * fps
            
            # Calculate lead angles
            lead_yaw = angular_vx * frames_to_impact
            lead_pitch = angular_vy * frames_to_impact
        else:
            lead_yaw = 0
            lead_pitch = 0
        
        return (lead_yaw, lead_pitch)
    
    def apply_gravity_compensation(self, pitch, distance, projectile_speed=50):
        """
        Adjust pitch angle to compensate for projectile drop
        
        Args:
            pitch: Initial pitch angle
            distance: Distance to target in meters
            projectile_speed: Projectile speed in m/s
            
        Returns:
            Compensated pitch angle
        """
        if projectile_speed <= 0 or distance <= 0:
            return pitch
        
        # Calculate time of flight
        time_of_flight = distance / projectile_speed
        
        # Calculate drop due to gravity: d = 0.5 * g * t^2
        gravity = 9.81  # m/s²
        drop = 0.5 * gravity * time_of_flight**2
        
        # Convert drop to angle adjustment
        if distance > 0:
            drop_angle = math.degrees(math.atan(drop / distance))
            compensated_pitch = pitch + drop_angle
        else:
            compensated_pitch = pitch
        
        return compensated_pitch
    
    def smooth_angles(self, target_yaw, target_pitch, smoothing_factor=0.3):
        """
        Smooth angle transitions to avoid jerky movement
        
        Args:
            target_yaw: Desired yaw angle
            target_pitch: Desired pitch angle
            smoothing_factor: 0-1, higher = smoother but slower
            
        Returns:
            (smoothed_yaw, smoothed_pitch)
        """
        # Exponential smoothing
        # new_value = old_value * smoothing + target * (1 - smoothing)
        smoothed_yaw = (self.current_yaw * smoothing_factor + 
                       target_yaw * (1 - smoothing_factor))
        smoothed_pitch = (self.current_pitch * smoothing_factor + 
                         target_pitch * (1 - smoothing_factor))
        
        # Update current angles
        self.current_yaw = smoothed_yaw
        self.current_pitch = smoothed_pitch
        
        return (smoothed_yaw, smoothed_pitch)
    
    def constrain_angles(self, yaw, pitch):
        """
        Limit angles to servo physical constraints
        
        Args:
            yaw: Desired yaw angle
            pitch: Desired pitch angle
            
        Returns:
            (constrained_yaw, constrained_pitch)
        """
        # Clamp to limits
        constrained_yaw = max(self.yaw_min, min(self.yaw_max, yaw))
        constrained_pitch = max(self.pitch_min, min(self.pitch_max, pitch))
        
        return (constrained_yaw, constrained_pitch)
    
    def calculate_aiming_solution(self, pixel_pos, velocity, distance):
        """
        Complete aiming solution with lead and compensation
        
        Args:
            pixel_pos: (x, y) target position in pixels
            velocity: (vx, vy) target velocity in pixels/frame
            distance: Distance to target in meters
            
        Returns:
            (final_yaw, final_pitch): Angles to aim at
        """
        # Convert pixel position to angles
        base_yaw, base_pitch = self.pixel_to_angle(pixel_pos[0], pixel_pos[1])
        
        # Calculate lead for moving target
        lead_yaw, lead_pitch = self.calculate_lead_angle(
            velocity, distance, config.PROJECTILE_SPEED
        )
        
        # Apply lead
        yaw_with_lead = base_yaw + lead_yaw
        pitch_with_lead = base_pitch + lead_pitch
        
        # Apply gravity compensation
        pitch_compensated = self.apply_gravity_compensation(
            pitch_with_lead, distance, config.PROJECTILE_SPEED
        )
        
        # Smooth the angles
        smoothed_yaw, smoothed_pitch = self.smooth_angles(
            yaw_with_lead, pitch_compensated, config.SMOOTHING_FACTOR
        )
        
        # Constrain to servo limits
        final_yaw, final_pitch = self.constrain_angles(smoothed_yaw, smoothed_pitch)
        
        return (final_yaw, final_pitch)

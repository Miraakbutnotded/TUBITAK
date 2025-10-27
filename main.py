"""
Main entry point for the Air Defense Turret System
This file integrates all components and runs the main control loop
"""

from detector import ObjectDetector
from tracker import TargetTracker
from aiming import AimingSystem
from turret_controller import TurretController
from threat_analyzer import ThreatAnalyzer
import cv2
import config
import utils
import time


def main():
    """
    Main control loop
    """
    print("=" * 60)
    print("Air Defense Turret System")
    print("=" * 60)
    
    # Initialize all system components
    print("\n[1/6] Initializing Object Detector...")
    detector = ObjectDetector(
        model_path=config.YOLO_MODEL_PATH,
        confidence_threshold=config.CONFIDENCE_THRESHOLD
    )
    
    print("[2/6] Initializing Target Tracker...")
    tracker = TargetTracker(
        max_history=config.MAX_TRACK_HISTORY,
        max_distance=config.MAX_MATCH_DISTANCE,
        track_timeout=config.TRACK_TIMEOUT
    )
    
    print("[3/6] Initializing Threat Analyzer...")
    threat_analyzer = ThreatAnalyzer(
        frame_width=config.FRAME_WIDTH,
        frame_height=config.FRAME_HEIGHT
    )
    
    print("[4/6] Initializing Aiming System...")
    aiming_system = AimingSystem(
        frame_width=config.FRAME_WIDTH,
        frame_height=config.FRAME_HEIGHT,
        fov_horizontal=config.HORIZONTAL_FOV,
        fov_vertical=config.VERTICAL_FOV,
        yaw_min=config.YAW_MIN,
        yaw_max=config.YAW_MAX,
        pitch_min=config.PITCH_MIN,
        pitch_max=config.PITCH_MAX
    )
    
    print("[5/6] Initializing Turret Controller...")
    turret = TurretController(
        port=config.SERIAL_PORT,
        baudrate=config.BAUDRATE,
        timeout=config.SERIAL_TIMEOUT
    )
    
    # Try to connect to hardware
    if not turret.connect():
        print("WARNING: Could not connect to turret hardware")
        print("Running in simulation mode (aiming only, no firing)")
    
    print("[6/6] Starting camera feed...")
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, config.FPS)
    
    if not cap.isOpened():
        print("ERROR: Could not open camera")
        return
    
    print("\n" + "=" * 60)
    print("System Ready!")
    print("=" * 60)
    print("\nKeyboard Controls:")
    print("  q - Quit")
    print("  e - Emergency Stop")
    print("  f - Manual Fire (when target locked)")
    print("  a - Arm/Disarm System")
    print("  d - Toggle Debug Visualization")
    print("\n" + "=" * 60 + "\n")
    
    # System state
    show_debug = config.SHOW_DETECTIONS
    target_locked = False
    locked_target_id = None
    
    # FPS calculation
    start_time = time.time()
    frame_count = 0
    
    utils.log_event("System started")
    
    try:
        while True:
            # Read frame
            ret, frame = cap.read()
            if not ret:
                print("Failed to read frame")
                break
            
            frame_count += 1
            display_frame = frame.copy()
            
            # STEP 1: Detect objects
            detections = detector.detect(frame)
            
            # STEP 2: Update tracker with detections
            tracks = tracker.update(detections)
            
            # STEP 3: Select highest priority target
            locked_target_id = threat_analyzer.select_target(tracks)
            target_locked = locked_target_id is not None
            
            # STEP 4: Calculate aiming solution if target locked
            if target_locked:
                track_info = tracker.get_track_info(locked_target_id)
                
                if track_info and track_info['position']:
                    # Get target information
                    position = track_info['position']
                    velocity = track_info['velocity']
                    bbox = track_info['bbox']
                    
                    # Estimate distance
                    bbox_width = bbox[2] - bbox[0]
                    bbox_height = bbox[3] - bbox[1]
                    distance = threat_analyzer.estimate_distance(
                        bbox_width, bbox_height, track_info['class_name']
                    )
                    
                    # Calculate aiming angles
                    yaw, pitch = aiming_system.calculate_aiming_solution(
                        position, velocity, distance
                    )
                    
                    # Send aim command to turret
                    turret.aim(yaw, pitch)
                    
                    # Draw locked target indicator
                    if show_debug:
                        x, y = int(position[0]), int(position[1])
                        utils.draw_crosshair(display_frame, x, y, (0, 0, 255), 30)
                        
                        # Show aiming info
                        info_text = f"TARGET LOCKED | Yaw:{utils.format_angle(yaw)} Pitch:{utils.format_angle(pitch)} | Dist:{distance:.1f}m"
                        utils.put_text_with_background(
                            display_frame, info_text, (10, 30),
                            color=(0, 0, 255), bg_color=(0, 0, 0)
                        )
                        
                        # Auto-fire if enabled and within threshold
                        angle_error = abs(yaw) + abs(pitch)
                        if config.AUTO_FIRE_ENABLED and angle_error < config.LOCK_THRESHOLD_DEGREES:
                            turret.fire()
            
            # Visualization
            if show_debug:
                # Draw all detections
                if config.SHOW_DETECTIONS:
                    display_frame = detector.draw_detections(display_frame, detections)
                
                # Draw tracks
                if config.SHOW_TRACKS:
                    for track_id, track_info in tracks.items():
                        positions = track_info.get('positions', [])
                        if positions:
                            color = (0, 0, 255) if track_id == locked_target_id else (255, 0, 0)
                            utils.draw_track_trail(display_frame, positions, color)
                
                # Draw predictions
                if config.SHOW_PREDICTIONS and locked_target_id:
                    predicted_pos = tracker.predict_position(
                        locked_target_id, config.PREDICTION_FRAMES
                    )
                    if predicted_pos:
                        utils.draw_crosshair(
                            display_frame, 
                            int(predicted_pos[0]), int(predicted_pos[1]),
                            (255, 255, 0), 15
                        )
                
                # Draw center crosshair
                if config.SHOW_CROSSHAIR:
                    utils.draw_crosshair(
                        display_frame,
                        config.FRAME_WIDTH // 2,
                        config.FRAME_HEIGHT // 2,
                        (0, 255, 0), 20
                    )
                
                # Show system status
                status = turret.get_status()
                status_color = (0, 255, 0) if status['armed'] else (0, 165, 255)
                status_text = "ARMED" if status['armed'] else "DISARMED"
                if status['emergency_stopped']:
                    status_text = "EMERGENCY STOP"
                    status_color = (0, 0, 255)
                
                utils.put_text_with_background(
                    display_frame, status_text, 
                    (config.FRAME_WIDTH - 150, 30),
                    color=status_color, bg_color=(0, 0, 0)
                )
                
                # Show FPS and track count
                fps = utils.calculate_fps(start_time, frame_count)
                info = f"FPS: {fps:.1f} | Tracks: {len(tracks)}"
                utils.put_text_with_background(
                    display_frame, info, (10, config.FRAME_HEIGHT - 20),
                    color=(255, 255, 255), bg_color=(0, 0, 0)
                )
            
            # Display frame
            cv2.imshow("Air Defense Turret System", display_frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\nShutting down...")
                break
            elif key == ord('e'):
                print("\n!!! EMERGENCY STOP !!!")
                turret.emergency_stop()
            elif key == ord('f') and target_locked:
                print("Manual fire!")
                turret.fire()
            elif key == ord('a'):
                status = turret.get_status()
                if status['armed']:
                    turret.disarm()
                    print("System DISARMED")
                else:
                    if status['emergency_stopped']:
                        turret.reset_emergency_stop()
                    turret.arm()
                    print("System ARMED")
            elif key == ord('d'):
                show_debug = not show_debug
                print(f"Debug visualization: {'ON' if show_debug else 'OFF'}")
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("\nCleaning up...")
        turret.close()
        cap.release()
        cv2.destroyAllWindows()
        utils.log_event("System shutdown")
        print("Goodbye!")


if __name__ == "__main__":
    main()

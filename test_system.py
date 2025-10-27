"""
Simple test script to verify all modules are working
"""

import sys

print("Testing Air Defense Turret System Components...")
print("=" * 60)

# Test 1: Import all modules
print("\n[Test 1] Importing modules...")
try:
    from detector import ObjectDetector
    from tracker import TargetTracker
    from aiming import AimingSystem
    from turret_controller import TurretController
    from threat_analyzer import ThreatAnalyzer
    import config
    import utils
    print("✓ All modules imported successfully")
except Exception as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

# Test 2: Initialize components
print("\n[Test 2] Initializing components...")
try:
    detector = ObjectDetector(confidence_threshold=0.5)
    print("✓ ObjectDetector initialized")
    
    tracker = TargetTracker(max_history=30, max_distance=100)
    print("✓ TargetTracker initialized")
    
    threat_analyzer = ThreatAnalyzer(frame_width=640, frame_height=480)
    print("✓ ThreatAnalyzer initialized")
    
    aiming = AimingSystem(frame_width=640, frame_height=480)
    print("✓ AimingSystem initialized")
    
    turret = TurretController(port='COM3', baudrate=115200)
    print("✓ TurretController initialized")
    
except Exception as e:
    print(f"✗ Initialization failed: {e}")
    sys.exit(1)

# Test 3: Test utility functions
print("\n[Test 3] Testing utility functions...")
try:
    distance = utils.calculate_distance_2d((0, 0), (3, 4))
    assert distance == 5.0, "Distance calculation failed"
    print("✓ calculate_distance_2d")
    
    center = utils.calculate_center((10, 20, 30, 40))
    assert center == (20, 30), "Center calculation failed"
    print("✓ calculate_center")
    
    angle_str = utils.format_angle(45.5)
    print(f"✓ format_angle: {angle_str}")
    
except Exception as e:
    print(f"✗ Utility test failed: {e}")
    sys.exit(1)

# Test 4: Test aiming calculations
print("\n[Test 4] Testing aiming system...")
try:
    yaw, pitch = aiming.pixel_to_angle(320, 240)
    print(f"✓ pixel_to_angle: yaw={yaw:.2f}°, pitch={pitch:.2f}°")
    
    constrained = aiming.constrain_angles(100, -50)
    print(f"✓ constrain_angles: {constrained}")
    
    smoothed = aiming.smooth_angles(10, 20)
    print(f"✓ smooth_angles: {smoothed}")
    
except Exception as e:
    print(f"✗ Aiming test failed: {e}")
    sys.exit(1)

# Test 5: Test tracker
print("\n[Test 5] Testing tracker...")
try:
    # Simulate detections
    fake_detection = {
        'bbox': (100, 100, 200, 200),
        'confidence': 0.95,
        'class_id': 0,
        'class_name': 'drone'
    }
    
    tracks = tracker.update([fake_detection])
    print(f"✓ Tracker updated, {len(tracks)} tracks active")
    
    if len(tracks) > 0:
        track_id = list(tracks.keys())[0]
        velocity = tracker.get_target_velocity(track_id)
        print(f"✓ get_target_velocity: {velocity}")
        
        predicted = tracker.predict_position(track_id, 5)
        print(f"✓ predict_position: {predicted}")
    
except Exception as e:
    print(f"✗ Tracker test failed: {e}")
    sys.exit(1)

# Test 6: Test threat analyzer
print("\n[Test 6] Testing threat analyzer...")
try:
    if len(tracks) > 0:
        track_id = list(tracks.keys())[0]
        track_info = tracker.get_track_info(track_id)
        
        score = threat_analyzer.calculate_threat_score(track_info)
        print(f"✓ calculate_threat_score: {score:.3f}")
        
        target = threat_analyzer.select_target(tracks)
        print(f"✓ select_target: {target}")
        
        distance = threat_analyzer.estimate_distance(100, 100, 'drone')
        print(f"✓ estimate_distance: {distance:.1f}m")
    
except Exception as e:
    print(f"✗ Threat analyzer test failed: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("All tests passed! ✓")
print("=" * 60)
print("\nSystem is ready to run. Execute: python main.py")

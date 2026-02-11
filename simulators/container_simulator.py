"""
Container Arrival Simulator
Generates realistic container arrival events for testing
"""

import time
import random
import requests
from datetime import datetime
from typing import List

# API endpoint
API_URL = "http://localhost:8000/api/v1/events/gate/container-arrival"

# Sample data pools
CONTAINER_SIZES = ["20FT", "40FT", "45FT"]
CONTAINER_TYPES = ["DRY", "REEFER", "HAZMAT", "OOG"]
DESTINATION_TYPES = ["IMPORT", "EXPORT", "TRANSHIP"]
CARGO_TYPES = [
    "ELECTRONICS", "FURNITURE", "CLOTHING", "MACHINERY",
    "FOOD", "CHEMICALS", "AUTO_PARTS", "TEXTILES"
]
HAZMAT_CLASSES = ["CLASS_3", "CLASS_8", "CLASS_9"]
VESSEL_NAMES = ["MSC GULSUN", "EVER GIVEN", "HMM ALGECIRAS", "CMA CGM ANTOINE"]
SHIPPING_LINES = ["MAEU", "MSCU", "CMDU", "HLCU", "COSCO"]


def generate_container_id() -> str:
    """Generate realistic container number"""
    line = random.choice(SHIPPING_LINES)
    number = random.randint(100000, 999999)
    check_digit = random.randint(0, 9)
    return f"{line}{number}{check_digit}"


def generate_container_arrival() -> dict:
    """Generate realistic container arrival data"""
    container_type = random.choice(CONTAINER_TYPES)
    size = random.choice(CONTAINER_SIZES)
    
    # Weight based on size
    if size == "20FT":
        weight = random.randint(5000, 22000)
    elif size == "40FT":
        weight = random.randint(10000, 30000)
    else:  # 45FT
        weight = random.randint(12000, 32000)
    
    data = {
        "container_id": generate_container_id(),
        "size": size,
        "type": container_type,
        "weight_kg": weight,
        "priority": random.choice([1, 2, 2, 2, 3]),  # Weighted towards NORMAL
        "destination_type": random.choice(DESTINATION_TYPES),
        "cargo_type": random.choice(CARGO_TYPES),
        "truck_id": f"TRK{random.randint(1, 100):03d}",
        "booking_number": f"BK{random.randint(100000, 999999)}"
    }
    
    # Add type-specific fields
    if container_type == "REEFER":
        data["temperature_required"] = random.choice([-20, -18, -5, 2, 4])
    
    if container_type == "HAZMAT":
        data["hazmat_class"] = random.choice(HAZMAT_CLASSES)
    
    # 30% chance to have vessel association
    if random.random() < 0.3:
        data["vessel_name"] = random.choice(VESSEL_NAMES)
    
    return data


def send_container_arrival(data: dict) -> bool:
    """Send container arrival to API"""
    try:
        response = requests.post(API_URL, json=data)
        
        if response.status_code == 201:
            result = response.json()
            print(f"✓ Container {data['container_id']} - "
                  f"{data['size']} {data['type']} - "
                  f"{data['weight_kg']}kg - "
                  f"Priority {data['priority']}")
            return True
        else:
            print(f"✗ Failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error sending request: {e}")
        return False


def simulate_arrivals(
    num_containers: int = 10,
    delay_seconds: float = 1.0,
    burst_mode: bool = False
):
    """
    Simulate container arrivals
    
    Args:
        num_containers: Number of containers to generate
        delay_seconds: Delay between containers
        burst_mode: If True, send all at once without delay
    """
    print("=" * 60)
    print("ATYard Container Arrival Simulator")
    print("=" * 60)
    print(f"Generating {num_containers} containers...")
    print(f"Delay: {delay_seconds}s" if not burst_mode else "Burst mode: NO delay")
    print(f"API: {API_URL}")
    print("=" * 60)
    print()
    
    successful = 0
    failed = 0
    
    for i in range(num_containers):
        print(f"[{i+1}/{num_containers}] ", end="")
        
        # Generate and send
        data = generate_container_arrival()
        success = send_container_arrival(data)
        
        if success:
            successful += 1
        else:
            failed += 1
        
        # Delay between requests
        if not burst_mode and i < num_containers - 1:
            time.sleep(delay_seconds)
    
    print()
    print("=" * 60)
    print(f"Summary:")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Total: {num_containers}")
    print("=" * 60)


def simulate_realistic_traffic(duration_minutes: int = 5):
    """
    Simulate realistic container traffic with varying arrival rates
    
    Args:
        duration_minutes: How long to run the simulation
    """
    print("=" * 60)
    print("ATYard Realistic Traffic Simulator")
    print("=" * 60)
    print(f"Duration: {duration_minutes} minutes")
    print(f"Simulating varying arrival rates...")
    print("=" * 60)
    print()
    
    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    container_count = 0
    
    while time.time() < end_time:
        # Vary arrival rate (1-5 containers per minute)
        containers_this_minute = random.randint(1, 5)
        
        for _ in range(containers_this_minute):
            data = generate_container_arrival()
            send_container_arrival(data)
            container_count += 1
            
            # Random delay within the minute
            time.sleep(random.uniform(5, 15))
    
    print()
    print("=" * 60)
    print(f"Simulation complete!")
    print(f"  Total containers: {container_count}")
    print(f"  Duration: {duration_minutes} minutes")
    print(f"  Average rate: {container_count / duration_minutes:.1f} containers/min")
    print("=" * 60)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        
        if mode == "test":
            # Quick test - 5 containers
            simulate_arrivals(num_containers=5, delay_seconds=1)
            
        elif mode == "burst":
            # Burst mode - 20 containers at once
            simulate_arrivals(num_containers=20, burst_mode=True)
            
        elif mode == "realistic":
            # Realistic traffic for 5 minutes
            simulate_realistic_traffic(duration_minutes=5)
            
        elif mode == "load":
            # Load test - 100 containers
            simulate_arrivals(num_containers=100, delay_seconds=0.5)
            
        else:
            print(f"Unknown mode: {mode}")
            print("Usage: python container_simulator.py [test|burst|realistic|load]")
    else:
        # Default - 10 containers with 2 second delay
        simulate_arrivals(num_containers=10, delay_seconds=2)

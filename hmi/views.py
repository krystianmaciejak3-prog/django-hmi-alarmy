from django.shortcuts import render, redirect


TEMP_LIMITS = (10.0, 80.0)
PRESSURE_LIMITS = (2.0, 8.0)
VIBRATION_LIMITS = (0.0, 4.5)
SERVICE_LIMIT = 10000


devices = [
    {
        "id": "PMP-001",
        "name": "Pompa główna",
        "type": "pompa",
        "location": "Hala A",
        "temperature": 65.3,
        "pressure": 6.1,
        "vibration": 2.8,
        "hours": 12450,
    },
    {
        "id": "PMP-002",
        "name": "Pompa obiegowa",
        "type": "pompa",
        "location": "Hala A",
        "temperature": 72.0,
        "pressure": 5.8,
        "vibration": 3.1,
        "hours": 8900,
    },
    {
        "id": "CMP-001",
        "name": "Sprężarka nr 1",
        "type": "sprężarka",
        "location": "Hala B",
        "temperature": 82.5,
        "pressure": 7.9,
        "vibration": 4.8,
        "hours": 15200,
    },
    {
        "id": "FAN-001",
        "name": "Wentylator chłodzenia",
        "type": "wentylator",
        "location": "Hala B",
        "temperature": 45.0,
        "pressure": 0.0,
        "vibration": 1.2,
        "hours": 6300,
    },
    {
        "id": "PMP-003",
        "name": "Pompa dozująca",
        "type": "pompa",
        "location": "Hala C",
        "temperature": 55.8,
        "pressure": 3.2,
        "vibration": 5.1,
        "hours": 20100,
    },
    {
        "id": "HTR-001",
        "name": "Grzałka elektryczna",
        "type": "grzałka",
        "location": "Hala C",
        "temperature": 95.0,
        "pressure": 0.0,
        "vibration": 0.5,
        "hours": 4200,
    },
]


confirmed_alarms = []


def generate_alarms():
    alarms = []

    for device in devices:
        temp = device["temperature"]
        pressure = device["pressure"]
        vibration = device["vibration"]
        hours = device["hours"]

        if not (TEMP_LIMITS[0] <= temp <= TEMP_LIMITS[1]):
            alarm_id = f"{device['id']}-TEMP"
            alarms.append({
                "id": alarm_id,
                "device_id": device["id"],
                "priority": "CRITICAL",
                "message": f"Temperatura poza zakresem: {temp}°C",
                "acknowledged": alarm_id in confirmed_alarms,
            })

        if pressure > 0 and not (PRESSURE_LIMITS[0] <= pressure <= PRESSURE_LIMITS[1]):
            alarm_id = f"{device['id']}-PRESS"
            alarms.append({
                "id": alarm_id,
                "device_id": device["id"],
                "priority": "WARNING",
                "message": f"Ciśnienie poza zakresem: {pressure} bar",
                "acknowledged": alarm_id in confirmed_alarms,
            })

        if not (VIBRATION_LIMITS[0] <= vibration <= VIBRATION_LIMITS[1]):
            alarm_id = f"{device['id']}-VIB"
            alarms.append({
                "id": alarm_id,
                "device_id": device["id"],
                "priority": "CRITICAL",
                "message": f"Wibracje poza zakresem: {vibration} mm/s",
                "acknowledged": alarm_id in confirmed_alarms,
            })

        if hours > SERVICE_LIMIT:
            alarm_id = f"{device['id']}-SERVICE"
            alarms.append({
                "id": alarm_id,
                "device_id": device["id"],
                "priority": "WARNING",
                "message": f"Urządzenie wymaga przeglądu: {hours} h",
                "acknowledged": alarm_id in confirmed_alarms,
            })

    return alarms


def dashboard(request):
    alarms = generate_alarms()

    for device in devices:
        device["status"] = "OK"

        for alarm in alarms:
            if alarm["device_id"] == device["id"] and alarm["priority"] == "CRITICAL":
                device["status"] = "ALARM"

    critical_count = 0
    warning_count = 0
    unconfirmed_count = 0

    for alarm in alarms:
        if alarm["priority"] == "CRITICAL":
            critical_count += 1

        if alarm["priority"] == "WARNING":
            warning_count += 1

        if not alarm["acknowledged"]:
            unconfirmed_count += 1

    context = {
        "devices": devices,
        "alarms": alarms,
        "critical_count": critical_count,
        "warning_count": warning_count,
        "unconfirmed_count": unconfirmed_count,
        "total_devices": len(devices),
    }

    return render(request, "hmi/dashboard.html", context)


def confirm_alarm(request, alarm_id):
    if alarm_id not in confirmed_alarms:
        confirmed_alarms.append(alarm_id)

    return redirect("dashboard")
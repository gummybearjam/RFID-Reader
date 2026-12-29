import serial
import serial.tools.list_ports
import webbrowser
import time
import subprocess
import platform

VIDEO_URL_REAL = "https://youtu.be/vL8uCX4x29U"  
VIDEO_URL_FALSE= "https://youtube.com/shorts/lSLJVNeuwLY?feature=share"  
BAUD_RATE = 9600

def find_arduino_port():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        port_info = f"{port.device} {port.description} {port.hwid}".lower()
        if any(keyword in port_info for keyword in ["arduino", "ch340", "mega", "usbmodem", "usbserial"]):
            print(f"[+] Found Arduino on port: {port.device}")
            return port.device
    return ports[0].device if ports else None

def launch_video_fullscreen(url):
    target_url = url
    if "youtube.com/embed/" in url:
        video_id = url.split("embed/")[1].split("?")[0]
        target_url = f"https://www.youtube.com/watch?v={video_id}"

    if platform.system() == "Darwin":
        try:
            subprocess.run(["open", "-a", "Google Chrome", target_url])
            time.sleep(2.0)
            applescript = '''
            tell application "Google Chrome"
                activate
                delay 0.5
                tell application "System Events"
                    keystroke "f"
                end tell
            end tell
            '''
            subprocess.run(["osascript", "-e", applescript])
            return
        except Exception as e:
            print(f"[!] Fullscreen launch error: {e}")

    webbrowser.open_new_tab(target_url)

def main():
    port = find_arduino_port()
    if not port:
        print("[-] Error: No Arduino detected.")
        return

    try:
        print(f"[+] Connecting to Arduino on {port}...")
        ser = serial.Serial(port, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("[+] Connected! Listening for RFID card scans...")

        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if line:
                    print(f"[SERIAL]: {line}")
                    if "ACTION_TRIGGER:CARD_1" in line:
                        print(f"[!] Access Granted! Launching YouTube video...")
                        launch_video_fullscreen(VIDEO_URL_REAL)
                    elif "ACTION_TRIGGER:CARD_2" in line:
                        print(f"[!] Access Granted! Launching YouTube video...")
                        launch_video_fullscreen(VIDEO_URL_FALSE)
                    elif "ACCESS_DENIED" in line:
                        print("[x] Access Denied tag detected.")

    except serial.SerialException as e:
        print(f"[-] Serial error: {e}")
    except KeyboardInterrupt:
        print("\n[+] Exiting program.")

if __name__ == "__main__":
    main()

import datetime
import time
import threading
import platform

def play_sound():
    """
    Play a sound when the alarm goes off.
    """
    if platform.system() == 'Windows':
        import winsound
        winsound.Beep(2500, 1000)  # 2500 Hz frequency, 1000 ms duration
    else:
        import os
        os.system('afplay /System/Library/Sounds/Glass.aiff')  # on Mac
        # os.system('aplay /usr/share/sounds/alsa/Front_Center.wav')  # on Linux

def set_alarm(alarm_time):
    """
    Wait until the alarm time and play a sound when it's reached.
    """
    print(f"Alarm set for {alarm_time.strftime('%Y-%m-%d %H:%M:%S')}")
    while True:
        time.sleep(1)
        now = datetime.datetime.now()
        if now >= alarm_time:
            print("Wake up!")
            threading.Thread(target=play_sound).start()
            break

def main():
    # Get the current time
    now = datetime.datetime.now()

    # Get the alarm time from the user
    alarm_hour = int(input("Enter the alarm hour (24-hour format): "))
    alarm_minute = int(input("Enter the alarm minute: "))
    alarm_second = int(input("Enter the alarm second: "))

    # Create a datetime object for the alarm time
    alarm_time = now.replace(hour=alarm_hour, minute=alarm_minute, second=alarm_second)

    # If the alarm time is earlier than the current time, add a day
    if alarm_time < now:
        alarm_time += datetime.timedelta(days=1)

    # Set the alarm
    set_alarm(alarm_time)

if __name__ == "__main__":
    main()

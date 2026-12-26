"""ATLAS Quantum Lab. Local Windows serial console for three native USB boards."""
import hashlib
from pathlib import Path
import subprocess
import sys
import time
import serial
from serial.tools.list_ports import comports

ROOT = Path(__file__).resolve().parent
ROLES = ('satellite', 'alice', 'bob')

def verify(role):
    file = ROOT / 'firmware' / (role + '.bin')
    manifest = (ROOT / 'firmware' / 'SHA256SUMS.txt').read_text().splitlines()
    expected = dict(line.split()[::-1] for line in manifest)
    if hashlib.sha256(file.read_bytes()).hexdigest() != expected[file.name]:
        raise ValueError('Checksum mismatch. Extract a fresh copy of the kit.')
    return file

def choose_port(prompt):
    devices = sorted(comports(), key=lambda d: d.device)
    for d in devices:
        print(d.device, d.description)
    port = input(prompt + ' (example COM5, blank cancels): ').strip().upper()
    if port not in [d.device.upper() for d in devices]:
        raise ValueError('No listed port selected.')
    return port

def flash(role):
    image = verify(role)
    print('Connect only the target 4 MB ESP32-C3. Close all serial monitors.')
    port = choose_port('Select ' + role)
    cmd = [sys.executable, '-m', 'esptool', '--chip', 'esp32c3', '--port', port,
           '--baud', '115200']
    # Identify the part before requesting permission to overwrite the board.
    subprocess.run(cmd + ['flash_id'], check=True)
    print('Stop unless this is the correct board with 4 MB flash.')
    print('This overwrites existing firmware and may erase stored data.')
    if input(f'Type {role} to write {port}: ').strip() != role:
        return
    subprocess.run(cmd + ['write_flash', '0x0', str(image)], check=True)
    print('Write completed. Tap RESET with BOOT released. Label this board', role)

def test():
    print('Connect all three. Bob only needs power and the shared key wire.')
    s = choose_port('Satellite port')
    a = choose_port('Alice port')
    if s == a:
        raise ValueError('Choose different ports.')
    with serial.Serial(s, 115200, timeout=.1) as sat, serial.Serial(a, 115200, timeout=.1) as alice:
        print("Wait for Bob's Radio linked. Use /n to issue a new pair.")
        while True:
            x = input('/n = new pair | A-Z = send letter | /q = menu > ').strip().upper()
            if x == '/Q':
                break
            if x == '/N':
                sat.write(b'N')
            elif len(x) == 1 and 'A' <= x <= 'Z':
                alice.write(x.encode('ascii'))
            else:
                continue
            time.sleep(1.2)
            for name, device in [('Satellite',sat), ('Alice',alice)]:
                if device.in_waiting:
                    print(name, device.read(device.in_waiting).decode(errors='replace').strip())
            print('Read both OLEDs. Only Bob can confirm decoding.')

def main():
    while True:
        print('\nATLAS  |  Quantum Communication Laboratory')
        choice = input('1 Satellite   2 Alice   3 Bob   4 Bench test   5 Verify files   Q Quit > ').strip()
        try:
            if choice in ('1','2','3'):
                flash(ROLES[int(choice)-1])
            elif choice == '4':
                test()
            elif choice == '5':
                for role in ROLES:
                    print('Verified',verify(role).name)
            elif choice.upper() == 'Q':
                return
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            print('Stopped:',error)
            print('Check the kit, COM selection, data cable and boot mode. See the guide.')

if __name__ == '__main__':
    main()

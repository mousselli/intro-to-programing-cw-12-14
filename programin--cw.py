def read_ppm(path):
    try:
        # Try opening file first
        with open(path, "rb") as f:

            if not path.lower().endswith(".ppm"):
                print("Error: Please make sure the file is a PPM (.ppm) image.")
                return None

            # read magic number
            mode = f.readline().strip()
            if mode not in (b"P3", b"P6"):
                print("Error: Invalid PPM format. Only P3 and P6 are supported.")
                return None

            # skip comment
            def read_line():
                line = f.readline().strip()
                while line.startswith(b"#"):
                    line = f.readline().strip()
                return line

            # Read header
            w, h = map(int, read_line().split())
            maxc = int(read_line())

            if mode == b"P3":
                pixels = []
                for line in f:
                    if not line.startswith(b"#"):
                        pixels += map(int, line.split())
            else:
                pixels = list(f.read())

        print(f"Image loaded successfully ({w} x {h}).")
        return mode.decode(), w, h, maxc, pixels

    except FileNotFoundError:
        print("Error: File not found. Please check the filename and try again.")
    except Exception:
        print("Error: Failed to read the PPM file.")
    return None


def write_ppm(path, mode, w, h, maxc, pixels):
    try:
        with open(path, "wb") as f:
            f.write(f"{mode}\n{w} {h}\n{maxc}\n".encode())
            if mode == "P3":
                for i in range(0, len(pixels), 3):
                    f.write(
                        f"{pixels[i]} {pixels[i+1]} {pixels[i+2]}\n".encode())
            else:
                f.write(bytearray(pixels))
        print(f"Output file saved as '{path}'.")
    except Exception:
        print("Error: Could not write the output file.")


def hide(pixels, msg):
    bits = "".join(f"{ord(c):08b}" for c in msg) + "00000011"
    if len(bits) > len(pixels):
        print("Error: Message is too long to fit inside this image.")
        return None

    for i, b in enumerate(bits):
        pixels[i] = (pixels[i] & ~1) | int(b)

    print("Message hidden successfully.")
    return pixels


def extract(pixels):
    bits = "".join(str(p & 1) for p in pixels)
    msg = ""

    for i in range(0, len(bits), 8):
        c = int(bits[i:i+8], 2)
        if c == 3:
            print("Hidden message extracted successfully.")
            return msg
        if c < 32 or c > 126:
            print("No valid hidden message found.")
            return None
        msg += chr(c)

    print("No hidden message detected.")
    return None


#  MAIN

cmd = input("Choose an action (hide / extract): ").strip().lower()

if cmd == "hide":
    data = read_ppm(input("Enter input PPM filename: ").strip())
    if not data:
        exit()

    msg = input("Enter message to hide: ")
    out = input("Enter output PPM filename: ").strip()

    mode, w, h, maxc, pix = data
    pix = hide(pix, msg)
    if pix:
        write_ppm(out, mode, w, h, maxc, pix)

elif cmd == "extract":
    data = read_ppm(input("Enter PPM filename to extract from: ").strip())
    if not data:
        exit()

    message = extract(data[-1])
    if message:
        print("Extracted message:")
        print(message)

else:
    print("Error: Unknown command. Please enter 'hide' or 'extract'.")

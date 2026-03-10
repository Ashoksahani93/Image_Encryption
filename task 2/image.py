from PIL import Image
import numpy as np
import os

def swap_channels(image_array, mode='encrypt'):
    """
    Swaps red and blue channels for encryption.
    Decryption does the same swap (since swapping twice restores original).
    """
    # Create a copy to avoid modifying original
    swapped = image_array.copy()
    # Swap red (index 0) and blue (index 2)
    swapped[:, :, [0, 2]] = swapped[:, :, [2, 0]]
    return swapped

def xor_encrypt(image_array, key=42):
    """
    Applies XOR with a constant key to each pixel value.
    XOR is symmetric: encrypting twice with same key restores original.
    """
    return image_array ^ key

def add_encrypt(image_array, key=50, mode='encrypt'):
    """
    Adds a constant to each pixel for encryption, subtracts for decryption.
    Handles overflow by modulo 256 (wrap around).
    """
    if mode == 'encrypt':
        return (image_array + key) % 256
    else:
        return (image_array - key) % 256

def process_image(input_path, output_path, operation, key=None, mode='encrypt'):
    """
    Main function to load, process, and save an image.
    
    Parameters:
    - input_path: path to input image
    - output_path: path to save result
    - operation: 'swap', 'xor', or 'add'
    - key: integer key for xor/add (ignored for swap)
    - mode: 'encrypt' or 'decrypt' (for add operation)
    """
    # Open image and convert to RGB (to handle all formats consistently)
    img = Image.open(input_path).convert('RGB')
    img_array = np.array(img, dtype=np.uint8)
    
    if operation == 'swap':
        # Swapping is symmetric: same for encrypt/decrypt
        result_array = swap_channels(img_array)
    elif operation == 'xor':
        if key is None:
            key = 42  # default
        result_array = xor_encrypt(img_array, key)
    elif operation == 'add':
        if key is None:
            key = 50
        result_array = add_encrypt(img_array, key, mode)
    else:
        raise ValueError("Operation must be 'swap', 'xor', or 'add'")
    
    # Convert back to image and save
    result_img = Image.fromarray(result_array, 'RGB')
    result_img.save(output_path)
    print(f"Image saved to {output_path}")

def main():
    print("=== Simple Image Encryption Tool ===")
    print("Supported operations:")
    print("  swap - swap red and blue channels (symmetric)")
    print("  xor  - XOR each pixel with a key (symmetric)")
    print("  add  - add/subtract a constant (wrap-around, reversible)")
    
    input_path = input("Enter input image path: ").strip()
    if not os.path.exists(input_path):
        print("File not found.")
        return
    
    output_path = input("Enter output image path: ").strip()
    op = input("Choose operation (swap/xor/add): ").strip().lower()
    if op not in ('swap', 'xor', 'add'):
        print("Invalid operation.")
        return
    
    key = None
    if op in ('xor', 'add'):
        try:
            key = int(input("Enter key (integer 0-255): "))
            if key < 0 or key > 255:
                print("Key should be between 0 and 255. Using default.")
                key = 42 if op == 'xor' else 50
        except:
            print("Invalid key, using default.")
            key = 42 if op == 'xor' else 50
    
    if op == 'add':
        mode = input("Encrypt or decrypt? (e/d): ").strip().lower()
        if mode.startswith('e'):
            mode = 'encrypt'
        elif mode.startswith('d'):
            mode = 'decrypt'
        else:
            print("Assuming encrypt.")
            mode = 'encrypt'
    else:
        mode = 'encrypt'  # not used for swap/xor but passed
    
    process_image(input_path, output_path, op, key, mode)

if __name__ == "__main__":
    main()
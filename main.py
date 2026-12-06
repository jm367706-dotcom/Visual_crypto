import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np


class VisualCryptographyApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Visual Cryptography - 2 out of 2")
        self.root.state("zoomed")

        self.original_image = None
        self.share1 = None
        self.share2 = None

        # Main title
        title = tk.Label(
            root,
            text="Visual Cryptography",
            font=("Arial", 24, "bold")
        )
        title.pack(pady=8)

        subtitle = tk.Label(
            root,
            text="2 out of 2 Secret Sharing Scheme",
            font=("Arial", 13)
        )
        subtitle.pack()

        # Buttons
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Select Image",
            width=18,
            command=self.select_image
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            button_frame,
            text="Generate Shares",
            width=18,
            command=self.generate_shares
        ).grid(row=0, column=1, padx=10)

        tk.Button(
            button_frame,
            text="Reconstruct Image",
            width=18,
            command=self.reconstruct_image
        ).grid(row=0, column=2, padx=10)

        # Images area
        self.image_frame = tk.Frame(root)
        self.image_frame.pack(pady=5, expand=True)

        self.labels = {}

        names = [
            "Original Image",
            "Share 1",
            "Share 2",
            "Reconstructed Image"
        ]

        for index, name in enumerate(names):

            row = index // 2
            col = index % 2

            frame = tk.Frame(
                self.image_frame,
                bd=2,
                relief="groove",
                padx=8,
                pady=5
            )

            frame.grid(
                row=row,
                column=col,
                padx=12,
                pady=6
            )

            tk.Label(
                frame,
                text=name,
                font=("Arial", 13, "bold")
            ).pack(pady=4)

            label = tk.Label(
                frame,
                text="No Image",
                width=400,
                height=220,
                bg="#eeeeee",
                font=("Arial", 12)
            )

            label.pack()

            self.labels[name] = label

        # Status
        self.status = tk.Label(
            root,
            text="Please select an image to start.",
            font=("Arial", 11),
            fg="blue"
        )
        self.status.pack(pady=8)

    # Select Image
    def select_image(self):

        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp")
            ]
        )

        if not file_path:
            return
        print("Selected file:", file_path)

        image = Image.open(file_path)
        print("Image opened:", image.size)
        try:

            image = Image.open(file_path).convert("L")

            image.thumbnail((350, 350))

            self.original_image = image

            self.share1 = None
            self.share2 = None

            self.display_image(
                image,
                "Original Image"
            )

            self.clear_image("Share 1")
            self.clear_image("Share 2")
            self.clear_image("Reconstructed Image")

            self.status.config(
                text="Image loaded successfully!"
            )

        except Exception as e:

            messagebox.showerror(
                "Image Error",
                str(e)
            )

    # Display Image
    def display_image(self, image, name):

        display = image.copy()

        display.thumbnail((380, 200))

        photo = ImageTk.PhotoImage(display)

        self.labels[name].config(
            image=photo,
            text="",
            width=380,
            height=200
        )

        self.labels[name].image = photo

    # Clear Image
    def clear_image(self, name):

        self.labels[name].config(
            image="",
            text="No Image"
        )

        self.labels[name].image = None

    # Generate Shares
    def generate_shares(self):

        if self.original_image is None:

            messagebox.showwarning(
                "Warning",
                "Please select an image first!"
            )
            return

        image_array = np.array(self.original_image)

        height, width = image_array.shape

        # Convert to binary image
        binary_image = image_array < 128

        # Six possible patterns
        patterns = np.array([
            [0, 0, 255, 255],
            [0, 255, 0, 255],
            [0, 255, 255, 0],
            [255, 0, 0, 255],
            [255, 0, 255, 0],
            [255, 255, 0, 0]
        ], dtype=np.uint8)

        # Random pattern selection
        random_indices = np.random.randint(
            0,
            6,
            size=(height, width)
        )

        base_patterns = patterns[random_indices]

        # Create shares
        share1 = base_patterns.copy()
        share2 = base_patterns.copy()

        # Reverse Share 2 for black pixels
        share2[binary_image] = (
            255 - base_patterns[binary_image]
        )

        # Expand each pixel into 2x2 subpixels
        share1 = share1.reshape(
            height, width, 2, 2
        ).transpose(0, 2, 1, 3)

        share2 = share2.reshape(
            height, width, 2, 2
        ).transpose(0, 2, 1, 3)

        share1 = share1.reshape(
            height * 2,
            width * 2
        )

        share2 = share2.reshape(
            height * 2,
            width * 2
        )

        self.share1 = Image.fromarray(share1)
        self.share2 = Image.fromarray(share2)

        self.display_image(
            self.share1,
            "Share 1"
        )

        self.display_image(
            self.share2,
            "Share 2"
        )

        self.clear_image("Reconstructed Image")

        self.status.config(
            text="Two shares generated successfully!"
        )

    # Reconstruct Image
    def reconstruct_image(self):

        if self.share1 is None or self.share2 is None:

            messagebox.showwarning(
                "Warning",
                "Generate shares first!"
            )
            return

        array1 = np.array(self.share1)
        array2 = np.array(self.share2)

        # Overlay shares
        reconstructed = np.minimum(
            array1,
            array2
        )

        result = Image.fromarray(reconstructed)

        self.display_image(
            result,
            "Reconstructed Image"
        )

        self.status.config(
            text="Secret image reconstructed successfully!"
        )


# Run Application
if __name__ == "__main__":

    root = tk.Tk()

    app = VisualCryptographyApp(root)

    root.mainloop()

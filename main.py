import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import random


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

            img_box = tk.Frame(
                frame,
                width=380,
                height=200,
                bg="#eeeeee"
            )
            img_box.pack_propagate(False)
            img_box.pack()

            label = tk.Label(
                img_box,
                text="No Image",
                bg="#eeeeee",
                font=("Arial", 12)
            )

            label.pack(expand=True, fill="both")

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
            text=""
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

        width, height = self.original_image.size
        pixels = self.original_image.load()

        # Create empty grayscale images with 2x2 expansion
        share1 = Image.new("L", (width * 2, height * 2))
        share2 = Image.new("L", (width * 2, height * 2))
        s1 = share1.load()
        s2 = share2.load()

        # Six possible patterns
        patterns = [
            (0, 0, 255, 255),
            (0, 255, 0, 255),
            (0, 255, 255, 0),
            (255, 0, 0, 255),
            (255, 0, 255, 0),
            (255, 255, 0, 0),
        ]

        for y in range(height):
            for x in range(width):
                p1 = random.choice(patterns)

                if pixels[x, y] < 128:
                    # Black pixel -> complement pattern
                    p2 = [255 - v for v in p1]
                else:
                    # White pixel -> same pattern
                    p2 = p1

                # Expand pixel into 2x2 subpixels
                s1[2 * x, 2 * y] = p1[0]
                s1[2 * x + 1, 2 * y] = p1[1]
                s1[2 * x, 2 * y + 1] = p1[2]
                s1[2 * x + 1, 2 * y + 1] = p1[3]

                s2[2 * x, 2 * y] = p2[0]
                s2[2 * x + 1, 2 * y] = p2[1]
                s2[2 * x, 2 * y + 1] = p2[2]
                s2[2 * x + 1, 2 * y + 1] = p2[3]

        self.share1 = share1
        self.share2 = share2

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

        width, height = self.share1.size
        s1 = self.share1.load()
        s2 = self.share2.load()

        result = Image.new("L", (width, height))
        res = result.load()

        # Overlay shares
        for y in range(height):
            for x in range(width):
                res[x, y] = min(s1[x, y], s2[x, y])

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

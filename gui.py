import tkinter as tk
import main
def start_listen():
    label.config(text="listening...")
    main()

# Create main window
root = tk.Tk()
root.title("Tkinter Test")
root.geometry("250x150")

# Create a label
label = tk.Label(root, text="Press the button!")
label.pack(pady=10)

# Create a button
button = tk.Button(root, text="Click Me", command=start_listen)
button.pack(pady=5)

# Run the Tkinter event loop
root.mainloop()
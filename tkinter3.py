import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Buat DB dan tabel
def init_db():
    with sqlite3.connect("nilai_siswa.db") as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS nilai_siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_siswa TEXT NOT NULL,
            biologi INTEGER NOT NULL,
            fisika INTEGER NOT NULL,
            inggris INTEGER NOT NULL,
            prediksi_fakultas TEXT NOT NULL      
        )
    """)

# Prediksi fakultas
def prediksi(bio, fis, ing):
    if bio > fis and bio > ing:
        return "Kedokteran"
    elif fis > bio and fis > ing:
        return "Teknik"
    elif ing > bio and ing > fis:
        return "Bahasa"
    # Jika nilai sama, prioritas Biologi > Fisika > Inggris
    if bio >= fis and bio >= ing:
        return "Kedokteran"
    if fis >= ing:
        return "Teknik"
    return "Bahasa"

# Insert dan update tabel
def submit():
    nama = e_nama.get().strip()
    try:
        bio = int(e_bio.get())
        fis = int(e_fis.get())
        ing = int(e_ing.get())
    except ValueError:
        messagebox.showerror("Error", "Nilai harus angka!")
        return
    if not nama:
        messagebox.showerror("Error", "Nama harus diisi!")
        return
    hasil = prediksi(bio, fis, ing)
    try:
        with sqlite3.connect("nilai_siswa.db") as conn:
            conn.execute("INSERT INTO nilai_siswa (nama_siswa, biologi, fisika, inggris, prediksi_fakultas) VALUES (?,?,?,?,?)",
                         (nama, bio, fis, ing, hasil))
        load_data()
        clear_entries()
        messagebox.showinfo("Prediksi", f"Prediksi Fakultas: {hasil}")
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Gagal menyimpan data: {str(e)}")

# Update data
def update_data():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Peringatan", "Pilih data yang ingin di-update!")
        return

    values = tree.item(selected, "values")
    nama_lama = values[0]  # digunakan sebagai kunci update

    nama_baru = e_nama.get().strip()

    try:
        bio = int(e_bio.get())
        fis = int(e_fis.get())
        ing = int(e_ing.get())
    except ValueError:
        messagebox.showerror("Error", "Nilai harus angka!")
        return

    if not nama_baru:
        messagebox.showerror("Error", "Nama harus diisi!")
        return

    hasil = prediksi(bio, fis, ing)

    try:
        with sqlite3.connect("nilai_siswa.db") as conn:
            conn.execute("""
                UPDATE nilai_siswa 
                SET nama_siswa=?, biologi=?, fisika=?, inggris=?, prediksi_fakultas=?
                WHERE nama_siswa=?
            """, (nama_baru, bio, fis, ing, hasil, nama_lama))

        load_data()
        clear_entries()
        messagebox.showinfo("Sukses", "Data berhasil diupdate!")
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Gagal mengupdate data: {str(e)}")

#Delete data
def delete_data():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Peringatan", "Pilih data yang ingin dihapus!")
        return
    
    values = tree.item(selected, "values")
    nama = values[0]  # nama digunakan untuk identifikasi baris

    confirm = messagebox.askyesno("Hapus", f"Yakin ingin menghapus data '{nama}'?")
    if not confirm:
        return

    try:
        with sqlite3.connect("nilai_siswa.db") as conn:
            conn.execute("DELETE FROM nilai_siswa WHERE nama_siswa = ?", (nama,))
        load_data()
        messagebox.showinfo("Sukses", "Data berhasil dihapus!")
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Gagal menghapus data: {str(e)}")

def clear_entries():
    e_nama.delete(0, tk.END)
    e_bio.delete(0, tk.END)
    e_fis.delete(0, tk.END)
    e_ing.delete(0, tk.END)

def load_data():
    for item in tree.get_children():
        tree.delete(item)
    try:
        conn = sqlite3.connect("nilai_siswa.db")
        cursor = conn.cursor()
        cursor.execute("SELECT nama_siswa, biologi, fisika, inggris, prediksi_fakultas FROM nilai_siswa")
        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", tk.END, values=row)
        conn.close()
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Gagal memuat data: {str(e)}")

init_db()

root = tk.Tk()
root.title("Prediksi Fakultas")
root.geometry("650x300")

# Frame kiri: input
frame1 = tk.Frame(root, padx=10)
frame1.pack(side="left", fill="y")

tk.Label(frame1, text="Nama Siswa").pack(anchor="w")
e_nama = tk.Entry(frame1, width=30)
e_nama.pack()

tk.Label(frame1, text="Nilai Biologi").pack(anchor="w")
e_bio = tk.Entry(frame1, width=10)
e_bio.pack()

tk.Label(frame1, text="Nilai Fisika").pack(anchor="w")
e_fis = tk.Entry(frame1, width=10)
e_fis.pack()

tk.Label(frame1, text="Nilai Inggris").pack(anchor="w")
e_ing = tk.Entry(frame1, width=10)
e_ing.pack()

btn_frame = tk.Frame(frame1)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Submit", command=submit, width=8).pack(side="left", padx=5)
tk.Button(btn_frame, text="Clear", command=clear_entries, width=8).pack(side="left")
tk.Button(btn_frame, text="Delete", command=delete_data, width=8).pack(side="left")
tk.Button(btn_frame, text="Update", command=update_data, width=8).pack(side="left")

# Frame kanan: tabel
frame2 = tk.Frame(root)
frame2.pack(side="right", fill="both", expand=True)

cols = ("Nama Siswa", "Biologi", "Fisika", "Inggris", "Prediksi Fakultas")
tree = ttk.Treeview(frame2, columns=cols, show="headings")
for c in cols:
    tree.heading(c, text=c)
    tree.column(c, width=100, anchor="center")
tree.pack(fill="both", expand=True)

load_data()
root.mainloop()

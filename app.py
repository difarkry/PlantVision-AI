from tensorflow.keras.models import load_model
from PIL import Image, ImageTk, ImageDraw
from tkinter import filedialog
from dotenv import load_dotenv
import ttkbootstrap as tb
from ttkbootstrap.toast import ToastNotification
import json
import requests
import threading
import numpy as np
import cv2
import ctypes
import os

# Load model dan env
MODEL_PATH = 'Models/plant_disease_model.keras'
load_dotenv('config/.env')



# Load font
pathfont_fdBold = 'font/PlayFair/static'
pathfont_sgBold = 'font/ScienceGothic/static'
ctypes.windll.gdi32.AddFontResourceW(os.path.abspath(pathfont_fdBold))
ctypes.windll.gdi32.AddFontResourceW(os.path.abspath(pathfont_sgBold))



class App(tb.Window):
    def __init__(self):
        super().__init__(themename='cyborg')
        self.model = load_model(MODEL_PATH)
        self.api_key = os.getenv("GROQ_API_KEY")
        self._initImage_()
        self.title('Aplikasi Prediksi Kesehatan daun')
        self.attributes('-fullscreen',True)
        self.bind('<Escape>',lambda e: self.destroyWindow_())
        self.container = tb.Frame(self)
        self.container.pack(fill='both',expand=True)
        self.mainPages()
        style = tb.Style()
        style.configure(
            'TButton',
            font=('Playfair Display', 16, 'bold'),
        )


    # Keluar dari program
    def destroyWindow_(self):
        return self.destroy()
    
    def _initImage_(self):
        self.images = {}
        image_file = {
            'landingimg' : (os.path.join('assets','landingimg.png'),(900,450),(20))
        }

        for name,(path, size, rad) in image_file.items():
            img = Image.open(path)
            img = img.resize(size)

            # Rounded image
            mask = Image.new('L',size,0)
            draw = ImageDraw.Draw(mask)

            draw.rounded_rectangle(
                (0,0, size[0],size[1]),
                radius=rad, # Besarnya lekukan
                fill=255
            )
            img.putalpha(mask)

            self.images[name] = ImageTk.PhotoImage(img)

    # mengatisipasi halaman bertumpuk
    def deletePages_(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def messageFloat(self, message):
        toast = tb.Toplevel(self)

        toast.overrideredirect(True)

        tb.Label(
            toast,
            text=message,
            font=('Science Gothic', 18, 'bold')
        ).pack(padx=20, pady=20)

        toast.after(2000, toast.destroy)

    def Reset_(self):
        self.uploaded_img = None
        self.selected_path = None
        self.buttonUP.config(state ='enable')
        self.preview_label.config(
            image = '',
            text='Belum ada gambar'
        )
    # Reset gambar
    def toastReset(self):
        self.Reset_()
        ToastNotification(
            title="Reset",
            message='Berhasil direset',
            duration=3000,
            bootstyle='info'
        ).show_toast()
    def showToast(self, title, msg, style='info'):
        ToastNotification(
            title=title,
            message=msg,
            duration=3000,
            bootstyle=style
        ).show_toast()    

    def openCamera(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.showToast(
                'Peringatan',
                'Kamera tidak ditemukan atau sedang digunakan aplikasi lain',
                'warning'
            )

            return
        self.showToast(
            'Berhasil',
            'Kamera berhasil dibuka',
            'success'
        )
        windowsName = 'PlantVision Camera' 
        while True:
            ret, frame = cap.read()

            if not ret:
                break

            cv2.imshow(
                'PlantVision Camera',
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key == 27 or key == ord('q'):  # ESC
                break

            if cv2.getWindowProperty(windowsName, cv2.WND_PROP_VISIBLE) < 1:
                break
        cap.release()
        cv2.destroyAllWindows()    


    # If not filetypes Float message
    def uploadImage(self):
        file_path = filedialog.askopenfilename(
            title='Pilih Gambar Daun',
            filetypes=[
                ('Image Files', '*.png *.jpg *.jpeg')
            ]
        )
        if not file_path:
            self.showToast(
                'Peringatan',
                'Tidak ada gambar yang dipilih',
                'warning'
            )
            return
        allowed_ext = (
            '.png',
            '.jpg',
            '.jpeg'
        )
        ext = os.path.splitext(
            file_path
        )[1].lower()
        if ext not in allowed_ext:
            self.showToast(
                'Format Tidak Didukung',
                'Gunakan file PNG, JPG, atau JPEG',
                'danger'
            )
            return
        try:
            img = Image.open(file_path)
            img.thumbnail((500, 350))
            self.user_img = ImageTk.PhotoImage(img)
            self.preview_label.config(
                image=self.user_img,
                text=''
            )
            self.selected_path = file_path
            self.showToast(
                'Berhasil',
                'Gambar berhasil diupload',
                'success'
            )
            self.buttonUP.config(state = 'disable')
        except Exception:
            self.showToast(
                'Error',
                'File gambar rusak atau tidak valid',
                'danger'
            )

    def predictImage(self):

        if not hasattr(self, 'selected_path') or not self.selected_path:
            self.showToast(
                'Peringatan',
                'Upload gambar daun terlebih dahulu',
                'warning'
            )
            return
        class_names = [
            'Pepper_bell___Bacterial_spot',
            'Pepper_bell___healthy',
            'Potato___Early_blight',
            'Potato___Late_blight',
            'Potato___healthy',
            'Tomato_Bacterial_spot',
            'Tomato_Early_blight',
            'Tomato_Late_blight',
            'Tomato_Leaf_Mold',
            'Tomato_Septoria_leaf_spot',
            'Tomato_Spider_mites',
            'Tomato_Target_Spot',
            'Tomato_Yellow_Leaf_Curl_Virus',
            'Tomato_mosaic_virus',
            'Tomato_healthy'
        ]

        try:
            img = Image.open(self.selected_path).convert("RGB")
            img = img.resize((128, 128))

            img_array = np.array(img) 
            img_array = np.expand_dims(img_array, axis=0)
            img_array = (img_array/127.5) -1

            prediction = self.model.predict(img_array)

            pred_index = np.argmax(prediction[0])
            confidence = prediction[0][pred_index] * 100
            pred_label = class_names[pred_index]



            self.showPredictionResult(
                pred_label,
                confidence,
                None
            )

        except Exception as e:
            print(f'Error : {e}')
            self.showToast(
                'Error',
                'Prediksi gagal. Cek format gambar atau model.',
                'danger'
            )
    def load_json(self, path):
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
  
    def get_llm_response(self, pred_label, confidence):


        if not self.api_key:
            return "AI sedang offline. API key tidak ditemukan."

        try:
            with open('data/prompt.txt','r',encoding='utf-8') as t:
                system_prompt = t.read()
                
            rag_data = self.load_json("data/rag.json")

            
            # rag_context = rag_data.get(pred_label, "Tidak ada konteks tambahan.")
            rag_context = rag_data.get("Tidak ada konteks tambahan.")

            user_prompt = f"""
    Prediksi model : {pred_label}
    Keyakinan : {confidence:%}

    Konteks RAG:
    {rag_context}

    Berikan penyebab dan solusi secara ringkas, jelas, dan praktis.
    """

            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.4
                },
                timeout=20
            )

            response.raise_for_status()

            return response.json()["choices"][0]["message"]["content"]

        except Exception:
            return "AI sedang offline. Gagal mengambil saran dari LLM."  
        
    def showPredictionResult(self, pred_label, confidence, llm_output=None):
        result_window = tb.Toplevel(self)
        result_window.title("Hasil Prediksi")
        result_window.geometry("760x560")
        result_window.resizable(False, False)
        result_window.transient(self)
        result_window.grab_set()
        container = tb.Frame(result_window, padding=24)
        container.pack(fill='both', expand=True)
        tb.Label(
            container,
            text="Hasil Analisis Daun",
            font=('Playfair Display', 24, 'bold'),
            bootstyle='light'
        ).pack(anchor='w', pady=(0, 18))

        top_frame = tb.Frame(container)
        top_frame.pack(fill='x', pady=(0, 16))

        pred_box = tb.Labelframe(
            top_frame,
            text="Prediksi",
            bootstyle="success",
            padding=18
        )
        pred_box.pack(side='left', fill='both', expand=True, padx=(0, 8))

        tb.Label(
            pred_box,
            text=pred_label.replace("_", " "),
            font=('Science Gothic', 16, 'bold'),
            bootstyle='success',
            wraplength=280,
            justify='center'
        ).pack(expand=True)

        conf_box = tb.Labelframe(
            top_frame,
            text="Keyakinan",
            bootstyle="info",
            padding=18
        )
        conf_box.pack(side='right', fill='both', expand=True, padx=(8, 0))

        tb.Label(
            conf_box,
            text=f'{confidence:.2f}%',
            font=('Science Gothic', 24, 'bold'),
            bootstyle='info'
        ).pack(expand=True)

        bottom_box = tb.Labelframe(
            container,
            text="Saran AI",
            bootstyle="secondary",
            padding=16
        )
        bottom_box.pack(fill='both', expand=True, pady=(0, 16))

        text_frame = tb.Frame(bottom_box)
        text_frame.pack(fill='both', expand=True)

        self.llm_text = tb.Text(
            text_frame,
            height=10,
            wrap='word',
            font=('Science Gothic', 11),
            padx=12,
            pady=12
        )
        self.llm_text.pack(side='left', fill='both', expand=True)

        scrollbar = tb.Scrollbar(
            text_frame,
            command=self.llm_text.yview,
            bootstyle='round'
        )
        scrollbar.pack(side='right', fill='y')

        self.llm_text.config(yscrollcommand=scrollbar.set)

        self.llm_text.insert('end', "Loading saran AI...")
        self.llm_text.config(state='disabled')

        action_frame = tb.Frame(container)
        action_frame.pack(fill='x')

        tb.Button(
            action_frame,
            text='Tutup',
            bootstyle='danger-outline',
            width=12,
            cursor='hand2',
            takefocus=0,
            command=result_window.destroy
        ).pack(side='right')

        threading.Thread(
            target=self.load_llm_async,
            args=(pred_label, confidence),
            daemon=True
        ).start()

    def load_llm_async(self, pred_label,confidence):
        result = self.get_llm_response(pred_label,confidence)
        def update_text():
            self.llm_text.config(state='normal')
            self.llm_text.delete('1.0', 'end')
            self.llm_text.insert('end', result)
            self.llm_text.config(state='disabled')

        self.after(0, update_text)
    # Landing Pages Frame
    def mainPages(self):
        self.deletePages_()

        button_frame = tb.Frame(self.container)
        button_frame.pack(fill='x',
                          padx=20,
                          pady=20
                          )
        tb.Button(
            button_frame,
            text='Keluar',
            takefocus=0,
            bootstyle="warning-outline",
            width=15,
            cursor='hand2',
            padding=(20,10),
            command= lambda:self.destroyWindow_()
        ).pack(
           side='left'
            )
        tb.Button(
            button_frame,
            text='Info',
            takefocus=0,
            bootstyle="warning-outline",
            width=15,
            cursor='hand2',
            padding=(20,10),
            command= lambda:self.messageFloat('Dataset : PlantVillage\nVersi : 1.0\nDev : Diodisius')

        ).pack(
           side='right'
            )

        tb.Label(
            self.container,
            text='PlantVision AI',
            font= ('Playfair Display',32)
        ).pack(pady=5,
               anchor='n')
        
        # Frame foto
        frame_foto = tb.Frame(self.container)
        frame_foto.pack(pady=5)
        tb.Label(
            frame_foto,
            image=self.images['landingimg']
        ).pack()

        tb.Button(
            self.container,
            text='Mulai Prediksi',
            bootstyle="success-outline",
            takefocus=0,
            width=20,
            cursor='hand2',
            padding=(20,10),
            command= lambda:self.predictPages()
        ).pack(anchor='n',pady=30)


   # Frame Prediksi
    def predictPages(self):
        self.deletePages_()   
        buttonFrame = tb.Frame(self.container)
        buttonFrame.pack(fill='x',padx=20,pady=20)
        tb.Button(
        buttonFrame,
        text='Kembali',
        takefocus=0,
        bootstyle="warning-outline",
        width=15,
        cursor='hand2',
        padding=(20,10),
        command= lambda:self.mainPages()
    ).pack(
   side='right'
    )
        tb.Button(
        buttonFrame,
        text='Reset',
        takefocus=0,
        bootstyle="warning-outline",
        width=15,
        cursor='hand2',
        padding=(20,10),
        command = lambda:self.toastReset()
    ).pack(
   side='left'
    )
        tb.Button(
        self.container,
        text='Mulai Prediksi',
        takefocus=0,
        bootstyle="warning-outline",
        width=15,
        cursor='hand2',
        padding=(20,10),
        command = lambda : self.predictImage()
    ).place(
        relx=.9,
        rely=.6,
        anchor='center'

    )

        picFrame = tb.Frame(self.container,
                            width=500,
                            height=450,
                            bootstyle='light')
        picFrame.pack(
                      padx=10,
                      pady=10 ,
                      expand=True)
        picFrame.propagate(False)
        # Gambar Upload
        self.preview_label = tb.Label(
            picFrame,
            text="Belum ada gambar",
            compound='top',
            bootstyle='secondary',
            font=('Science Gothic', 14),
            anchor='center'
        )

        self.preview_label.pack(
            fill='both',
            expand=True
        )
        buttonFrameBawah = tb.Frame(self.container,width=0,height=200)
        buttonFrameBawah.pack(fill='x',padx=20,pady=20)
        buttonFrameBawah.propagate(False)
        self.buttonUP = tb.Button(
        buttonFrameBawah,
        text='Upload',
        takefocus=0,
        bootstyle="warning-outline",
        width=15,
        cursor='hand2',
        padding=(20,10),
        command= lambda: self.uploadImage()
    )
        self.buttonUP.pack(
   padx=20,
   pady=20,
   side='left'
    )
        tb.Button(
        buttonFrameBawah,
        text='Buka Kamera',
        takefocus=0,
        state='disable',
        bootstyle="warning-outline",
        width=15,
        padding=(20,10),
        command= lambda : self.openCamera()
    ).pack(
   padx=20,
   pady=20,
   side='right'
    )

    



    # Running 
    def run(self):
        self.mainloop()

if __name__ == '__main__':
    app = App()
    app.run()

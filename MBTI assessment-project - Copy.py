import tkinter as tk
import keyword
from tkinter import messagebox
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image, ImageTk
import datetime
import os
import mysql.connector
import tkinter.filedialog as filedialog
import shutil
import bcrypt
import smtplib
import ssl
import random

class MBTIApp(tk.Tk):

#### Initializer ####
    def __init__(self):
        super().__init__()
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mithil@2008@",
        )
        self.c=self.conn.cursor()
        self.c.execute("CREATE DATABASE IF NOT EXISTS mbti_assessment")
        self.conn.database="mbti_assessment"
        self.c.execute("""CREATE TABLE IF NOT EXISTS results (
            Username VARCHAR(10),
            MBTI VARCHAR(4),
            IE VARCHAR(2),
            per_IE FLOAT,
            NS VARCHAR(2),
            per_NS FLOAT,
            TF VARCHAR(2),
            per_TF FLOAT,
            JP VARCHAR(2),
            per_JP FLOAT,
            Srno INT,
            Datetime varchar(45)
            )""")
        self.c.execute("""CREATE TABLE IF NOT EXISTS defaults (Username VARCHAR(10),
            MBTI VARCHAR(4),
            D_IE CHAR(1),
            D_per_IE FLOAT,
            D_NS CHAR(1),
            D_per_NS FLOAT,
            D_TF CHAR(1),
            D_per_TF FLOAT,
            D_JP CHAR(1),
            D_per_JP FLOAT
            )""")
                       
        self.c.execute("CREATE TABLE IF NOT EXISTS user(Username VARCHAR(10) PRIMARY KEY,Password VARCHAR(60),Email VARCHAR(100))")
        self.conn.commit()
        total=40
        self.ans={'1':-2,'2':-1,'3':0,'4':1,'5':2}
        self.geometry('1200x1000')
        self.title('MBTI assessment')
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.IMAGE_DIR = os.path.join(BASE_DIR, "images") 
        self.style = ttk.Style(self)
        self.style.theme_use('clam')
        self.style.configure('TFrame', background='#003366')
        self.style.configure('TLabel', background='#003366', foreground='white', font=('Arial', 12))
        self.style.configure('TButton',background='#3399CC', foreground='white',font=('Arial', 12, 'bold'),borderwidth=0,focusthickness=3,focuscolor='none')
        self.style.map('Primary.TButton',background=[('active', '#003366'),('!disabled', '#2B87B8')])
        self.style.configure('Header.TLabel', font=('Cooper Black', 20), foreground='#B1B1B1')
        self.style.configure('green.Horizontal.TProgressbar', troughcolor='lightgrey', background='green')
        self.style.configure('TEntry',
                        fieldbackground='#1A4E84', 
                        foreground='white',        
                        borderwidth=2,
                        padding=10)                
        self.style.map('TEntry',
                  bordercolor=[('focus', '#3399CC'), ('!focus', '#003366')],
                  relief=[('focus', 'solid'), ('!focus', 'solid')])
        logo_path = os.path.join(self.IMAGE_DIR, "logo.jpg")
        original_logo= Image.open(logo_path)
        self.style.configure('ResultRow.TFrame', background='#336699',foreground='white')
        image_logo=ImageTk.PhotoImage(original_logo)
        self.iconphoto(True, image_logo)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack()
        self.tab1 = tk.Frame(self.notebook,bg="#003366")
        self.tab2 = tk.Frame(self.notebook,bg="#003366")
        self.tab3 = tk.Frame(self.notebook,bg="#003366")
        self.tab4 = tk.Frame(self.notebook,bg="#003366")
        self.notebook.add(self.tab1, text='Home')
        self.notebook.add(self.tab2, text='What\'s MBTI')
        self.notebook.add(self.tab3, text='Personality Types')
        self.notebook.add(self.tab4, text='Friends')
        self.SENDER_EMAIL = "mbtiapplication.app@gmail.com"
        self.SENDER_PASSWORD = "tzub fkao atkf rhil"
        self.RECOVERY_CODES = {}
        self.usnm=None
        self.pw=None
        self.dmbti=None
        self.dperie=None
        self.dperns=None
        self.dpertf=None
        self.dperjp=None
        self.den=None
        self.dmi=None
        self.dna=None
        self.dta=None
        self.total=20
        self.ie=0
        self.ns=0
        self.tf=0
        self.jp=0
        self.score=[]
        self.n=0
        self.t=0
        self.questions={
            '''1.I enjoy being around people and attending social events''':['self.ie',-1],
            '''2.I tend to focus on the big picture rather than details''':['self.ns',1],
            '''3.I make decisions based on logic and objective analysis''':['self.tf',1],
            '''4.I enjoy planning and organizing my work and leisure activities''':['self.jp',-1],
            '''5.I prefer to work independently rather than in a team:''':['self.ie',1],
            '''6.I tend to trust my instincts and intuition''':['self.ns',1],
            '''7.I value harmony and cooperation in my relationships''':['self.tf',-1],
            '''8.I tend to be more spontaneous and flexible than planned and organized''':['self.jp',1],
            '''9.You regularly make new friends.''':['self.ie',-1],
            '''10.Complex and novel ideas excite you more than\nsimple and straightforward ones.''':['self.ns',1],
            '''11.You usually feel more persuaded by what\nresonates emotionally with you than by factual arguments.''':['self.tf',-1],
            '''12.Your living and working spaces are clean and organized.''':['self.jp',-1],
            '''13.You find the idea of networking or promoting\nyourself to strangers very daunting.''':['self.ie',1],
            '''14.You are not too interested in discussions about various\ninterpretations of creative works.''':['self.ns',-1],
            '''15.You prioritize being sensitive over being completely honest.''':['self.tf',-1],
            '''16.You often allow the day to unfold without any schedule at all.''':['self.jp',1],
            '''17.You enjoy participating in team-based activities.''':['self.ie',-1],
            '''18.You enjoy experimenting with new and untested approaches.''':['self.ns',1],
            '''19.You favor efficiency in decisions, even if it means\ndisregarding some emotional aspects.''':['self.tf',1],
            '''20.You prefer to do your chores before allowing yourself to relax.''':['self.jp',-1],
            }
          
           # '''21.You usually wait for others to introduce\nthemselves first at social gatherings.''':['self.ie',1],
           # '''22.You cannot imagine yourself writing fictional stories for a living.''':['self.ns',-1],
           # '''23.In disagreements, you prioritize proving your point\nover preserving the feelings of others.''':['self.tf',1],
           # '''24.You often end up doing things at the last possible moment.''':['self.jp',1],
           # '''25.You usually prefer to be around others rather than on your own.''':['self.ie',-1],
           # '''26.You enjoy debating ethical dilemmas.''':['self.ns',1],
           # '''27.You are not easily swayed by emotional arguments:''':['self.tf',1],
           # '''28.You find it challenging to maintain a\nconsistent work or study schedule.''':['self.jp',1],
           # '''29.Your friends would describe you as lively and outgoing.''':['self.ie',-1],
           # '''30.You become bored or lose interest when the\ndiscussion gets highly theoretical.''':['self.ns',-1],
           # '''31.You usually base your choices on objective\nfacts rather than emotional impressions.''':['self.tf',1],
           # '''32.You like to have a to-do list for each day.''':['self.jp',-1],
           # '''33.You avoid making phone calls.''':['self.ie',1],
           # '''34.You are drawn to various forms of\ncreative expression, such as writing.''':['self.ns',1],
           # '''35.When making decisions, you focus more on how the\naffected people might feel than on what is most logical or efficient.''':['self.tf',-1],
           # '''36.If your plans are interrupted, your top priority\nis to get back on track as soon as possible.''':['self.jp',-1],
           # '''37.You can easily connect with people you have just met.''':['self.ie',-1],
           # '''38.You enjoy exploring unfamiliar ideas and viewpoints.''':['self.ns',1],
           # '''39.Your emotions control you more than you control them.''':['self.tf',-1],
           # '''40.Your personal work style is closer to spontaneous \nbursts of energy than organized and consistent efforts.''':['self.jp',1]
           
        self.ques_array=list(self.questions.keys())
        self.Login()
        self.tab2_management()
        self.tab3_management()
        self.friends()
    def Back(self, cmd, tab):
        self.n=0
        back_path = os.path.join(self.IMAGE_DIR, "Back.png")
        original_back = Image.open(back_path)
        resize_back = original_back.resize((45, 45))
        image_back = ImageTk.PhotoImage(resize_back)
        back = tk.Button(tab, image=image_back, cursor='hand2', relief="flat", bg='#003366', command=cmd)
        back.image = image_back
        back.pack(pady=10)

    def Remove(self, tab):
        for widget in tab.winfo_children():
            widget.destroy()
            
####Login/Signin####
    def check_email(self):
        c=self.conn.cursor()
        self.Remove(self.tab1)
        def ahead():
            une=self.une_signin.get()
            c.execute("SELECT Password,Email FROM user WHERE Username=%s",(une,))
            data=c.fetchone()
            if data==None:
                messagebox.showerror('Error','Username does not exist')
                return
            email=data[1]
            hashed=data[0]
            self.page(une,hashed,email)
        ttk.Label(self.tab1, text='Username:', style='TLabel').pack(pady=10)
        self.une_signin = ttk.Entry(self.tab1, style='TEntry')
        self.une_signin.pack()
        clhr_path = os.path.join(self.IMAGE_DIR, "clhr.jpg")
        original_howc= Image.open(clhr_path)
        resize_howc=original_howc.resize((100,30))
        image_howc=ImageTk.PhotoImage(resize_howc)
        sginb=tk.Button(self.tab1,image=image_howc,cursor='hand2',relief="flat",bg='#003366',command=ahead)
        sginb.image=image_howc
        sginb.pack(pady=5)
        self.Back(self.Login,self.tab1)
        
    def page(self,usnm,hashed_password_str,email):
        reset_code = str(random.randint(100000, 999999))
        self.TEMP_SIGNUP_DATA = {
            'username': usnm,
            'hash': hashed_password_str,
            'email': email,
            'otp': reset_code 
        }
        data=self.TEMP_SIGNUP_DATA
        self.send_and_show_otp(data['email'], data['username'], data['otp'])
    def Login(self):
        self.Remove(self.tab1)
        self.usnm=None
        self.pw=None
        self.t=1
        title = ttk.Label(self.tab1, text='Login', style='Header.TLabel')
        title.pack(pady=5)

        ttk.Label(self.tab1, text='Username:', style='TLabel').pack(pady=10)
        self.une = ttk.Entry(self.tab1, style='TEntry')
        self.une.pack()

        ttk.Label(self.tab1, text='Password:', style='TLabel').pack(pady=10)
        self.passe = ttk.Entry(self.tab1, style='TEntry', show='*')
        self.passe.pack()
        def change_page():
            self.usnm=self.une.get()
            pd=self.passe.get()
            if self.usnm=='' or self.pw=='':
                messagebox.showerror('Error', 'Username and Password cannot be empty')
                return
            self.c.execute("SELECT Password FROM user WHERE Username=%s", (self.usnm,))
            details = self.c.fetchone()
            if details:
                stored_hash_str = details[0]
                input_pw_bytes = pd.encode('utf-8')
                stored_hash_bytes = stored_hash_str.encode('utf-8')
                if bcrypt.checkpw(input_pw_bytes, stored_hash_bytes):
                    self.c.execute("SELECT * FROM defaults where Username=%s",(self.usnm,))
                    details=self.c.fetchall()
                    self.c.execute("SELECT * FROM USER WHERE Username=%s",(self.usnm,))
                    details2=self.c.fetchall()
                    self.email=details2[0][2]
                    self.pw=details2[0][1]
                    if details != []:
                        self.dmbti=details[0][1]
                        self.den=details[0][2]
                        self.dperie=details[0][3]
                        self.dmi=details[0][4]
                        self.dperns=details[0][5]
                        self.dna=details[0][6]
                        self.dpertf=details[0][7]
                        self.dta=details[0][8]
                        self.dperjp=details[0][9]
                        self.Change2()
                        return
                    else:
                        self.Change2()
                        return
                else:
                    messagebox.showerror('Error', 'Username or Password is incorrect')
            else:
                messagebox.showerror('Error', 'Username or Password is incorrect') 
        
        Login_path = os.path.join(self.IMAGE_DIR, "Login4.jpg")
        original_pr= Image.open(Login_path)
        resize_pr=original_pr.resize((100,27))
        image_pr=ImageTk.PhotoImage(resize_pr)
        proceed=tk.Button(self.tab1,image=image_pr,cursor='hand2',relief="flat",bg='#003366',command=change_page)
        proceed.image=image_pr
        proceed.pack(pady=10)
        
        fsignin = ttk.Frame(self.tab1, style='TFrame')
        fsignin.pack(pady=10)
        
        signin = ttk.Label(fsignin, text="Don't have an account?", style='TLabel')
        signin.pack(side=tk.LEFT, padx=10)
        clhr_path = os.path.join(self.IMAGE_DIR, "clhr.jpg")
        original_howc= Image.open(clhr_path)
        resize_howc=original_howc.resize((60,18))
        image_howc=ImageTk.PhotoImage(resize_howc)
        sginb=tk.Button(fsignin,image=image_howc,cursor='hand2',relief="flat",bg='#003366',command=self.Signin)
        sginb.image=image_howc
        sginb.pack(side=tk.LEFT,padx=10)
        fsigninf = ttk.Frame(self.tab1, style='TFrame')
        fsigninf.pack(pady=5)
        signin = ttk.Label(fsigninf, text="Forgot Password?", style='TLabel')
        signin.pack(side=tk.LEFT, padx=10)
        sginb=tk.Button(fsigninf,image=image_howc,cursor='hand2',relief="flat",bg='#003366',command=self.check_email)
        sginb.image=image_howc
        sginb.pack(side=tk.LEFT,padx=10)
        if self.n>0:
            messagebox.showinfo('Success','Registration Successful')     
    def verify_otp_screen(self):
        self.Remove(self.tab1)
        
        ttk.Label(self.tab1, text="Enter the 6-Digit Code sent to your Email:", style='TLabel').pack(pady=10)
        self.otp_entry = ttk.Entry(self.tab1, style='TEntry')
        self.otp_entry.pack(pady=10)
        
        clhr_path = os.path.join(self.IMAGE_DIR, "clhr.jpg")
        original_howc= Image.open(clhr_path)
        resize_howc=original_howc.resize((100,30))
        image_howc=ImageTk.PhotoImage(resize_howc)
        sginb=tk.Button(self.tab1,image=image_howc,cursor='hand2',relief="flat",bg='#003366',command=self.final_commit_check)
        sginb.image=image_howc
        sginb.pack(pady=5)
        if self.t==1:
            self.Back(self.Login,self.tab1)
        elif self.t==2:
            self.Back(self.profile,self.tab1)
        
        
    def final_commit_check(self):
        entered_code = self.otp_entry.get().strip()
        stored_code = self.TEMP_SIGNUP_DATA.get('otp')
        
        if entered_code == stored_code:
            self.final_db_commit()
        else:
            messagebox.showerror("Error", "Invalid verification code.")

    def final_db_commit(self): 
        data = self.TEMP_SIGNUP_DATA
        
        try:
            self.c.execute("INSERT INTO user VALUES (%s,%s,%s)", 
                           (data['username'], data['hash'], data['email']))
            self.conn.commit()
            
            self.usnm = data['username']
            self.pw = data['password']
            
            self.TEMP_SIGNUP_DATA = {}
            
            messagebox.showinfo('Success', 'Registration Successful')
            self.Login()
            
        except mysql.connector.errors.DataError:
            messagebox.showerror('Error', 'Data input too long for database columns.')
        except mysql.connector.IntegrityError:
            if self.t==1:
                data = self.TEMP_SIGNUP_DATA
                self.usnm = data['username']
                self.pw = data['hash']
                self.npass(2)
            elif self.t==2:
                self.c.execute("UPDATE user SET Email = %s WHERE Username = %s", (self.email,self.usnm))
                self.conn.commit()
              
                self.Remove(self.tab1)
                def passc():
                    pass
                uprogress = ttk.Progressbar(self.tab1, orient="horizontal", length=300, mode="determinate",style='green.Horizontal.TProgressbar')
                uprogress.pack(pady=30)
                def animate_progress(current_value):
                    uprogress['value'] = current_value
                    if current_value < 100:
                        self.after(500, animate_progress, current_value + 20)
                    else:
                        self.Change2()
                animate_progress(20)
    def send_and_show_otp(self, recipient_email, username, reset_code):
        subject = "MBTI App OTP code"
        body = f"Dear {username},\n\nYour one-time Verification Code is: {reset_code}\n\nBest regards,\nMBTI Assessment "
        message = f"Subject: {subject}\n\n{body}"
        
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(host="smtp.gmail.com", port=587) as server: # Use your SMTP details
                server.starttls(context=context)
                server.login(self.SENDER_EMAIL, self.SENDER_PASSWORD)
                server.sendmail(self.SENDER_EMAIL, recipient_email, message)
            
            
            messagebox.showinfo("Success", f"Verification code sent to {recipient_email}")
            self.verify_otp_screen() 

        except smtplib.SMTPRecipientsRefused:
            messagebox.showerror("Error", f"Email address {recipient_email} does not exist.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send email. Check App Password/Network. Error: {e}")
    def go(self):
        
        usnm = self.une_signin.get().strip()
        pw = self.passe_signin.get()
        email = self.eide_signin.get().strip()
        if not usnm or not pw or not email:
            messagebox.showerror('Error', 'All fields are required.')
            return

        self.c.execute("SELECT Username FROM user WHERE Username=%s", (usnm,))
        if self.c.fetchone(): 
            messagebox.showerror('Error', 'Username already exists.')
            return

        password_bytes = pw.encode('utf-8')
        hashed_password_bytes = bcrypt.hashpw(password_bytes, bcrypt.gensalt(12))
        hashed_password_str = hashed_password_bytes.decode('utf-8')
        
        reset_code = str(random.randint(100000, 999999))

        self.TEMP_SIGNUP_DATA = {
            'username': usnm,
            'password':pw,
            'hash': hashed_password_str,
            'email': email,
            'otp': reset_code 
        }
        data=self.TEMP_SIGNUP_DATA
        self.send_and_show_otp(data['email'], data['username'], data['otp'])
    def Signin(self):
        cs = self.conn.cursor()
        self.Remove(self.tab1)
        self.t=1
        cs.execute("SELECT * FROM user")
        details = cs.fetchall()
        ttk.Label(self.tab1, text='Username:', style='TLabel').pack(pady=10)
        self.une_signin = ttk.Entry(self.tab1, style='TEntry')
        self.une_signin.pack()
        

        ttk.Label(self.tab1, text='Password:', style='TLabel').pack(pady=10)
        self.passe_signin = ttk.Entry(self.tab1, style='TEntry')
        self.passe_signin.pack()

        ttk.Label(self.tab1, text='Email ID:', style='TLabel').pack(pady=10)
        self.eide_signin = ttk.Entry(self.tab1, style='TEntry')
        self.eide_signin.pack()
        
    
        Login_path = os.path.join(self.IMAGE_DIR, "signin.jpg")
        original_pr= Image.open(Login_path)
        resize_pr=original_pr.resize((100,27))
        image_pr=ImageTk.PhotoImage(resize_pr)
        proceed=tk.Button(self.tab1,image=image_pr,cursor='hand2',relief="flat",bg='#003366',command=self.go)
        proceed.image=image_pr
        proceed.pack(pady=10)
        self.Back(self.Login, self.tab1)
        
#### What's MBTI #####
    def tab2_management(self):
        m_path = os.path.join(self.IMAGE_DIR, "mechanism.txt")
        m=open(m_path,"r")
        frame = tk.Frame(self.tab2)
        frame.pack(fill="both", expand=True)
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")
        canvas = tk.Canvas(frame, yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=canvas.yview)
        inner_frame = tk.Frame(canvas,bg='#003366')
        canvas.create_window((0, 0), window=inner_frame, anchor='nw')
        uds=tk.Label(inner_frame,text='UNDERSTANDING',font=('Cooper Black',20),fg='white',bg='#003366')
        uds.pack(pady=5)
        mbt=tk.Label(inner_frame,text='MBTI',font=('Cooper Black',20),fg='white',bg='#003366')
        mbt.pack()
        label = tk.Label(inner_frame, text=m.read(),fg='white',bg='#003366')
        label.pack(pady=10)
        inner_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        m.close()
        
#### 16 Personalities ####
    def type_brief(self,typen,name,s1,st1,s2,st2,s3,st3):
        self.Remove(self.tab3)
        s_path = os.path.join(self.IMAGE_DIR, "Strengths.txt")
        strength=open(s_path,"r")
        stn=strength.readlines()
        w_path = os.path.join(self.IMAGE_DIR, "Weakness.txt")
        weakness=open(w_path,"r")
        wkn=weakness.readlines()
        c_path = os.path.join(self.IMAGE_DIR, "Career.txt")
        career=open(c_path,"r")
        crr=career.readlines()
        framed = tk.Frame(self.tab3)
        framed.pack(fill="both", expand=True)
        scrollbard = tk.Scrollbar(framed)
        scrollbard.pack(side="right", fill="y")
        canvasd = tk.Canvas(framed, yscrollcommand=scrollbard.set)
        canvasd.pack(side="left", fill="both", expand=True)
        scrollbard.config(command=canvasd.yview)
        inner_framed = ttk.Frame(canvasd,style='TFrame')
        canvasd.create_window((0, 0), window=inner_framed, anchor='nw')
        typet= ttk.Label(inner_framed, text=typen,style='Header.TLabel')
        typet.pack(padx=100)
        sp1=tk.Label(inner_framed,text='--------------------------',fg='white',bg='#003366')
        sp1.pack()
        knas=ttk.Label(inner_framed,text='Known as',style='Header.TLabel')
        knas.pack()
        namet=ttk.Label(inner_framed,text=name,style='Header.TLabel')
        namet.pack()
        sp2=tk.Label(inner_framed,text='--------------------------',fg='white',bg='#003366')
        sp2.pack()
        strengtht= ttk.Label(inner_framed, text="Strengths",style='Header.TLabel')
        strengtht.pack(padx=100,pady=10)
        for i in range(s1,st1):
            strengthd = ttk.Label(inner_framed, text=stn[i].rstrip('\n'),style='TLabel')
            strengthd.pack()
        weaknesst= ttk.Label(inner_framed, text="Weakness",style='Header.TLabel')
        weaknesst.pack(padx=100,pady=10)
        for i in range(s2,st2):
            weaknessd = ttk.Label(inner_framed, text=wkn[i].rstrip('\n'),style='TLabel')
            weaknessd.pack()
        careert=ttk.Label(inner_framed,text="Potential Career Paths",style='Header.TLabel')
        careert.pack(pady=10)
        for i in range(s3,st3):
            weaknessd = ttk.Label(inner_framed, text=crr[i].rstrip('\n'),style='TLabel')
            weaknessd.pack()
        self.Back(self.tab3_management, self.tab3)
        inner_framed.update_idletasks()
        canvasd.config(scrollregion=canvasd.bbox("all"))
        strength.close()
        weakness.close()
        career.close()
    def tab3_management(self):
        self.Remove(self.tab3)
        frame3 = tk.Frame(self.tab3)
        frame3.pack(fill="both", expand=True)
        scrollbar3 = tk.Scrollbar(frame3)
        scrollbar3.pack(side="right", fill="y")
        canvas3 = tk.Canvas(frame3, yscrollcommand=scrollbar3.set)
        canvas3.pack(side="left", fill="both", expand=True)
        scrollbar3.config(command=canvas3.yview)
        inner_frame3 = ttk.Frame(canvas3,style='TFrame')
        canvas3.create_window((0, 0), window=inner_frame3, anchor='nw')
        Show=ttk.Label(inner_frame3,text="16 Personality type",style='Header.TLabel')
        Show.pack(fill="x",padx=50)
        analyst=tk.Label(inner_frame3,text='Analysts',font=("Cooper Black",14,"bold"),fg='purple',bg='#003366')
        analyst.pack()
        row_frame1=ttk.Frame(inner_frame3,style='TFrame')
        row_frame1.pack(fill="x",pady=10)
        intjl = tk.Label(row_frame1, text="INTJ",font=("Cooper Black",12,"bold"),fg='#D8BFD8',bg='#003366')
        intjl.pack(side=tk.LEFT,padx=5)
        intjb=tk.Button(row_frame1,text="INTJ Insights",bg='#D8BFD8',command=lambda:self.type_brief('INTJ','Architect',0,3,0,3,0,5))
        intjb.pack(side=tk.RIGHT,padx=50)
        row_frame2=ttk.Frame(inner_frame3,style='TFrame')
        row_frame2.pack(fill="x",pady=10)
        intpl = tk.Label(row_frame2, text="INTP",font=("Cooper Black",12,"bold"),fg='#D8BFD8',bg='#003366')
        intpl.pack(side=tk.LEFT,padx=5)
        intpb=tk.Button(row_frame2,text="INTP Insights",bg='#D8BFD8',command=lambda: self.type_brief('INTP','Logician',4,7,4,7,6,11))
        intpb.pack(side=tk.RIGHT,padx=50)
        row_frame3=ttk.Frame(inner_frame3,style='TFrame')
        row_frame3.pack(fill="x",pady=10)
        entjl = tk.Label(row_frame3, text="ENTJ",font=("Cooper Black",12,"bold"),fg='#D8BFD8',bg='#003366')
        entjl.pack(side=tk.LEFT,padx=5)
        entjb=tk.Button(row_frame3,text="ENTJ Insights",bg='#D8BFD8',command=lambda: self.type_brief('ENTJ','Commander',8,11,8,11,12,17))
        entjb.pack(side=tk.RIGHT,padx=50)
        row_frame4=ttk.Frame(inner_frame3,style='TFrame')
        row_frame4.pack(fill="x",pady=10)
        entpl = tk.Label(row_frame4, text="ENTP",font=("Cooper Black",12,"bold"),fg='#D8BFD8',bg='#003366')
        entpl.pack(side=tk.LEFT,padx=5)
        entpb=tk.Button(row_frame4,text="ENTP Insights",bg='#D8BFD8',command=lambda:self.type_brief('ENTP','Debater',12,15,12,15,18,23))
        entpb.pack(side=tk.RIGHT,padx=50)
        diplomats=tk.Label(inner_frame3,text='Diplomats',font=("Cooper Black",14,"bold"),fg='green',bg='#003366')
        diplomats.pack()
        row_frame5=ttk.Frame(inner_frame3,style='TFrame')
        row_frame5.pack(fill="x",pady=10)
        infjl = tk.Label(row_frame5, text="INFJ",font=("Cooper Black",12,"bold"),fg='#90EE90',bg='#003366')
        infjl.pack(side=tk.LEFT,padx=5)
        infjb=tk.Button(row_frame5,text="INFJ Insights",bg='#90EE90',command=lambda: self.type_brief('INFJ','Advocate',16,19,16,19,24,29))
        infjb.pack(side=tk.RIGHT,padx=50)
        row_frame6=ttk.Frame(inner_frame3,style='TFrame')
        row_frame6.pack(fill="x",pady=10)
        infpl = tk.Label(row_frame6, text="INFP",font=("Cooper Black",12,"bold"),fg='#90EE90',bg='#003366')
        infpl.pack(side=tk.LEFT,padx=5)
        infpb=tk.Button(row_frame6,text="INFP Insights",bg='#90EE90',command=lambda: self.type_brief('INFP','Mediator',20,23,20,23,30,35))
        infpb.pack(side=tk.RIGHT,padx=50)
        row_frame7=ttk.Frame(inner_frame3,style='TFrame')
        row_frame7.pack(fill="x",pady=10)
        enfjl = tk.Label(row_frame7, text="ENFJ",font=("Cooper Black",12,"bold"),fg='#90EE90',bg='#003366')
        enfjl.pack(side=tk.LEFT,padx=5)
        enfjb=tk.Button(row_frame7,text="ENFJ Insights",bg='#90EE90',command=lambda: self.type_brief('ENFJ','Protagonist',24,27,24,27,36,41))
        enfjb.pack(side=tk.RIGHT,padx=50)
        row_frame8=ttk.Frame(inner_frame3,style='TFrame')
        row_frame8.pack(fill="x",pady=10)
        enfpl = tk.Label(row_frame8, text="ENFP",font=("Cooper Black",12,"bold"),fg='#90EE90',bg='#003366')
        enfpl.pack(side=tk.LEFT,padx=5)
        enfpb=tk.Button(row_frame8,text="ENFP Insights",bg='#90EE90',command=lambda: self.type_brief('ENFP','Campaigner',28,31,28,31,42,47))
        enfpb.pack(side=tk.RIGHT,padx=50)
        sentinels=tk.Label(inner_frame3,text='Sentinels',font=("Cooper Black",14,"bold"),fg='#00BFFF',bg='#003366')
        sentinels.pack()
        row_frame9=ttk.Frame(inner_frame3,style='TFrame')
        row_frame9.pack(fill="x",pady=10)
        istjl = tk.Label(row_frame9, text="ISTJ",font=("Cooper Black",12,"bold"),fg='#87CEEB',bg='#003366')
        istjl.pack(side=tk.LEFT,padx=5)
        istjb=tk.Button(row_frame9,text="ISTJ Insights",bg='#87CEEB',command=lambda: self.type_brief('ISTJ','Logistician',32,35,32,35,48,53))
        istjb.pack(side=tk.RIGHT,padx=50)
        row_frame10=ttk.Frame(inner_frame3,style='TFrame')
        row_frame10.pack(fill="x",pady=10)
        isfjl = tk.Label(row_frame10, text="ISFJ",font=("Cooper Black",12,"bold"),fg='#87CEEB',bg='#003366')
        isfjl.pack(side=tk.LEFT,padx=5)
        isfjb=tk.Button(row_frame10,text="ISFJ Insights",bg='#87CEEB',command=lambda: self.type_brief('ISFJ','Defender',36,39,36,39,54,59))
        isfjb.pack(side=tk.RIGHT,padx=50)
        row_frame11=ttk.Frame(inner_frame3,style='TFrame')
        row_frame11.pack(fill="x",pady=10)
        estjl = tk.Label(row_frame11, text="ESTJ",font=("Cooper Black",12,"bold"),fg='#87CEEB',bg='#003366')
        estjl.pack(side=tk.LEFT,padx=5)
        estjb=tk.Button(row_frame11,text="ESTJ Insights",bg='#87CEEB',command=lambda: self.type_brief('ESTJ','Executive',40,43,40,43,60,65))
        estjb.pack(side=tk.RIGHT,padx=50)
        row_frame12=ttk.Frame(inner_frame3,style='TFrame')
        row_frame12.pack(fill="x",pady=10)
        esfjl = tk.Label(row_frame12, text="ESFJ",font=("Cooper Black",12,"bold"),fg='#87CEEB',bg='#003366')
        esfjl.pack(side=tk.LEFT,padx=5)
        esfjb=tk.Button(row_frame12,text="ESFJ Insights",bg='#87CEEB',command=lambda: self.type_brief('ESFJ','Consul',44,47,44,47,66,71))
        esfjb.pack(side=tk.RIGHT,padx=50)
        explorers=tk.Label(inner_frame3,text='Explorers',font=("Cooper Black",14,"bold"),fg='yellow',bg='#003366')
        explorers.pack()
        row_frame13=ttk.Frame(inner_frame3,style='TFrame')
        row_frame13.pack(fill="x",pady=10)
        istpl = tk.Label(row_frame13, text="ISTP",font=("Cooper Black",12,"bold"),fg='#F7DC6F',bg='#003366')
        istpl.pack(side=tk.LEFT,padx=5)
        istpb=tk.Button(row_frame13,text="ISTP Insights",bg='#F7DC6F',command=lambda: self.type_brief('ISTP','Virtuoso',48,51,48,51,72,77))
        istpb.pack(side=tk.RIGHT,padx=50)
        row_frame14=ttk.Frame(inner_frame3,style='TFrame')
        row_frame14.pack(fill="x",pady=10)
        isfpl = tk.Label(row_frame14, text="ISFP",font=("Cooper Black",12,"bold"),fg='#F7DC6F',bg='#003366')
        isfpl.pack(side=tk.LEFT,padx=5)
        isfpb=tk.Button(row_frame14,text="ISFP Insights",bg='#F7DC6F',command=lambda: self.type_brief('ISFP','Adventurer',52,55,52,55,78,83))
        isfpb.pack(side=tk.RIGHT,padx=50)
        row_frame15=ttk.Frame(inner_frame3,style='TFrame')
        row_frame15.pack(fill="x",pady=10)
        estpl = tk.Label(row_frame15, text="ESTP",font=("Cooper Black",12,"bold"),fg='#F7DC6F',bg='#003366')
        estpl.pack(side=tk.LEFT,padx=5)
        estpb=tk.Button(row_frame15,text="ESTP Insights",bg='#F7DC6F',command=lambda: self.type_brief('ESTP','Entrepreneur',56,59,56,59,84,89))
        estpb.pack(side=tk.RIGHT,padx=50)
        row_frame16=ttk.Frame(inner_frame3,style='TFrame')
        row_frame16.pack(fill="x",pady=10)
        esfpl = tk.Label(row_frame16, text="ESFP",font=("Cooper Black",12,"bold"),fg='#F7DC6F',bg='#003366')
        esfpl.pack(side=tk.LEFT,padx=5)
        esfpb=tk.Button(row_frame16,text="ESFP Insights",bg='#F7DC6F',command=lambda: self.type_brief('ESFP','Entertainer',60,63,60,63,90,95))
        esfpb.pack(side=tk.RIGHT,padx=50)
        inner_frame3.update_idletasks()
        canvas3.config(scrollregion=canvas3.bbox("all"))
        
#### Friends ####
    def friends(self):
        self.Remove(self.tab4)
        searchl = ttk.Label(self.tab4, text='Enter user name you want to search:', style='TLabel')
        searchl.pack()
        self.search_entry = ttk.Entry(self.tab4, style='TEntry')
        self.search_entry.pack()
        frame4 = ttk.Frame(self.tab4, style='TFrame')
        frame4.pack(fill="both", pady=5, expand=True)
        scrollbar4 = tk.Scrollbar(frame4)
        scrollbar4.pack(side="right", fill="y")
        self.canvas4 = tk.Canvas(frame4, yscrollcommand=scrollbar4.set)
        self.canvas4.pack(side="left", fill="both", expand=True)
        scrollbar4.config(command=self.canvas4.yview)
        self.inner_frame4 = tk.Frame(self.canvas4, bg='#003366')
        self.canvas4.create_window((0, 0), window=self.inner_frame4, anchor='nw')
        self.inner_frame4.update_idletasks()
        self.canvas4.config(scrollregion=self.canvas4.bbox("all"))
        def search_friend():
            self.Remove(self.inner_frame4)
            ipt = self.search_entry.get()
            cf = self.conn.cursor()
            cf.execute("SELECT * FROM defaults")
            details = cf.fetchall()
            found_user = False
            for i in details:
                if ipt.lower() in i[0].lower():
                    found_user = True
                    framef = ttk.Frame(self.inner_frame4, style='TFrame')
                    framef.pack(fill='x', pady=5)
                    usrid = ttk.Label(framef, text=i[0], style='Header.TLabel')
                    usrid.pack(side=tk.LEFT, padx=5)
                    vinfo_path = os.path.join(self.IMAGE_DIR, "vpro.jpg")
                    original_vinfo = Image.open(vinfo_path)
                    resize_vinfo = original_vinfo.resize((150, 45))
                    image_vinfo = ImageTk.PhotoImage(resize_vinfo)
                    vinfo = tk.Button(framef, image=image_vinfo, cursor='hand2', relief="flat", bg='#003366', command=lambda frd_name=i[0]: self.vpro(frd_name, self.tab4, self.friends))
                    vinfo.image = image_vinfo
                    vinfo.pack(padx=60)

            if not found_user:
                messagebox.showinfo("No User Found", "No user found with that name.")
            
        howc_path = os.path.join(self.IMAGE_DIR, "clhr.jpg")
        original_howc = Image.open(howc_path)
        resize_howc = original_howc.resize((100, 30))
        image_howc = ImageTk.PhotoImage(resize_howc)
        search_btn = tk.Button(self.tab4, image=image_howc, cursor='hand2', relief="flat", bg='#003366', command=search_friend)
        search_btn.image = image_howc
        search_btn.pack(pady=10)
        
        self.inner_frame4.update_idletasks()
        self.canvas4.config(scrollregion=self.canvas4.bbox("all"))
        
#### Home Page ####
    def Change2(self):
        self.Remove(self.tab1)
        self.n=0
        ttk.Label(self.tab1, text=f"Welcome {self.usnm}!", style='Header.TLabel').pack()
        frame_logo=tk.Frame(self.tab1,bg='#003366')
        frame_logo.pack(side=tk.LEFT,padx=40)
        mbti_pic_path = os.path.join(self.IMAGE_DIR, "MBTIpic.jpg")
        original_mbti= Image.open(mbti_pic_path)
        resize_mbti=original_mbti.resize((145,175))
        image_mbti=ImageTk.PhotoImage(resize_mbti)
        mbti_image=tk.Label(frame_logo,image=image_mbti,bg='#003366')
        mbti_image.image=image_mbti
        mbti_image.pack(pady=5,padx=10)
        frame_hbtn=tk.Frame(self.tab1,bg='#003366')
        frame_hbtn.pack(side=tk.LEFT,padx=40)
        taketest_path = os.path.join(self.IMAGE_DIR, "taketest.jpg")
        original_tkts= Image.open(taketest_path)
        resize_tkts=original_tkts.resize((100,30))
        image_tkts=ImageTk.PhotoImage(resize_tkts)
        tkts=tk.Button(frame_hbtn,image=image_tkts,cursor='hand2',relief="flat",bg='#003366',command=self.instrctn)
        tkts.image=image_tkts
        tkts.pack(pady=5)
        history_path = os.path.join(self.IMAGE_DIR, "history.jpg")
        original_his= Image.open(history_path)
        resize_his=original_his.resize((100,30))
        image_his=ImageTk.PhotoImage(resize_his)
        his=tk.Button(frame_hbtn,image=image_his,cursor='hand2',relief="flat",bg='#003366',command=self.history)
        his.image=image_his
        his.pack(pady=5)
        profile_path = os.path.join(self.IMAGE_DIR, "profile.jpg")
        original_pro= Image.open(profile_path)
        resize_pro=original_pro.resize((100,30))
        image_pro=ImageTk.PhotoImage(resize_pro)
        pro=tk.Button(frame_hbtn,image=image_pro,cursor='hand2',relief="flat",bg='#003366',command=self.profile)
        pro.image=image_pro
        pro.pack(pady=5)
        exit_path = os.path.join(self.IMAGE_DIR, "exit.jpg")
        original_exit= Image.open(exit_path)
        resize_exit=original_exit.resize((100,30))
        image_exit=ImageTk.PhotoImage(resize_exit)
        exitb=tk.Button(frame_hbtn,image=image_exit,cursor='hand2',relief="flat",bg='#003366',command=self.exitc)
        exitb.image=image_exit
        exitb.pack(pady=5)
        
#### Assessment ####
    def cantest(self):
        self.Remove(self.tab1)
        def dlt():
            self.Change2()
        def resume():
            self.scoring(self.ques_array[self.x],self.questions[self.ques_array[self.x]][0],self.questions[self.ques_array[self.x]][1])
        askd=ttk.Label(self.tab1,text='Do you really want to exit the test?',style='TLabel')
        askd.pack(pady=20)
        yorn=ttk.Frame(self.tab1,style='TFrame')
        yorn.pack(pady=10)
        yes_path = os.path.join(self.IMAGE_DIR, "yes.jpg")
        original_yes= Image.open(yes_path)
        resize_yes=original_yes.resize((90,80))
        image_yes=ImageTk.PhotoImage(resize_yes)
        yes=tk.Button(yorn,image=image_yes,cursor='hand2',relief="flat",bg='#003366',command=dlt)
        yes.image=image_yes
        yes.pack(side=tk.LEFT,padx=20)
        no_path = os.path.join(self.IMAGE_DIR, "no.jpg")
        original_no= Image.open(no_path)
        resize_no=original_no.resize((90,80))
        image_no=ImageTk.PhotoImage(resize_no)
        no=tk.Button(yorn,image=image_no,cursor='hand2',relief="flat",bg='#003366',command=resume)
        no.image=image_no
        no.pack(side=tk.LEFT,padx=20)
    def scoring(self, question, trait_str, mlp):
        self.Remove(self.tab1)
        progress = ttk.Progressbar(self.tab1, orient="horizontal", length=300, mode="determinate",style='green.Horizontal.TProgressbar')
        progress.pack(pady=5)
        progress["value"]=(self.x+1)*100/self.total
        ques = ttk.Label(self.tab1, text=question,style='TLabel')
        ques.pack(pady=10)
        button_frame = tk.Frame(self.tab1, bg='#003366')
        button_frame.pack(pady=10)
        
        def go_back():
            self.x -= 1
            self.scoring(self.ques_array[self.x], self.questions[self.ques_array[self.x]][0], self.questions[self.ques_array[self.x]][1])
        
        def apply_score(score_value):
            add = score_value * mlp
            if trait_str == 'self.ie':
                if self.x < len(self.score):
                    rsco = self.score.pop(self.x)
                    self.ie -= rsco
                    self.ie += add
                    self.score.insert(self.x, add)
                else:
                    self.ie += add
                    self.score.append(add)
            elif trait_str == 'self.ns':
                if self.x < len(self.score):
                    rsco = self.score.pop(self.x)
                    self.ns -= rsco
                    self.ns += add
                    self.score.insert(self.x, add)
                else:
                    self.ns += add
                    self.score.append(add)
            elif trait_str == 'self.tf':
                if self.x < len(self.score):
                    rsco = self.score.pop(self.x)
                    self.tf -= rsco
                    self.tf += add
                    self.score.insert(self.x, add)
                else:
                    self.tf += add
                    self.score.append(add)
            elif trait_str == 'self.jp':
                if self.x < len(self.score):
                    rsco = self.score.pop(self.x)
                    self.jp -= rsco
                    self.jp += add
                    self.score.insert(self.x, add)
                else:
                    self.jp += add
                    self.score.append(add)
            
            self.next_question()
    
        op1 = tk.Button(button_frame, text='1', font=('Arial',20), bg='#8B0A1A', command=lambda: apply_score(-2))
        op1.pack(side=tk.LEFT, padx=5)
        op2 = tk.Button(button_frame, text='2', font=('Arial',20), bg='#FF8080', command=lambda: apply_score(-1))
        op2.pack(side=tk.LEFT, padx=5)
        op3 = tk.Button(button_frame, text='3', font=('Arial',20), command=lambda: apply_score(0))
        op3.pack(side=tk.LEFT, padx=5)
        op4 = tk.Button(button_frame, text='4', font=('Arial',20), bg='#8BC34A', command=lambda: apply_score(1))
        op4.pack(side=tk.LEFT, padx=5)
        op5 = tk.Button(button_frame, text='5', font=('Arial',20), bg='#008000', command=lambda: apply_score(2))
        op5.pack(side=tk.LEFT, padx=5)
        
        if self.x == 0:
            pass
        else:
            self.Back(go_back, self.tab1)
        exit_path = os.path.join(self.IMAGE_DIR, "exitr.jpg")
        original_exit= Image.open(exit_path)
        resize_exit=original_exit.resize((45,45))
        image_exit=ImageTk.PhotoImage(resize_exit)
        exitb=tk.Button(self.tab1,text='Exit Test',image=image_exit,cursor='hand2',compound='top',relief="flat",fg='#FF3333',bg='#003366',command=self.cantest)
        exitb.image=image_exit
        exitb.pack(pady=5)

    def next_question(self):
        self.x += 1
        if self.x < len(self.ques_array):
            self.scoring(self.ques_array[self.x],self.questions[self.ques_array[self.x]][0],self.questions[self.ques_array[self.x]][1])
        else:
            self.display_results()
    def dscrtn(self,start,stop,image_path):
        self.Remove(self.tab1)
        original_type= Image.open(image_path)
        resize_type=original_type.resize((90,90))
        image_type=ImageTk.PhotoImage(resize_type)
        type=ttk.Label(self.tab1,image=image_type,style='TLabel')
        type.image=image_type
        type.pack(pady=5)
        for y in range(start,stop):
            dn=ttk.Label(self.tab1,text=self.dptn[y].rstrip('\n'),style='TLabel')
            dn.pack()
    def ttest(self):
        self.ie=0
        self.ns=0
        self.tf=0
        self.jp=0
        self.x=0
        self.score=[]
        self.scoring(self.ques_array[self.x], self.questions[self.ques_array[self.x]][0], self.questions[self.ques_array[self.x]][1])

#### Result ####
    def description(self):
        self.Remove(self.tab1)
        d_path = os.path.join(self.IMAGE_DIR, "descriptions.txt")
        d=open(d_path,"r")
        self.dptn=d.readlines()
        d.close()
        mbti_path = os.path.join(self.IMAGE_DIR, f"{self.mbti}.jpg")
        if(self.mbti=='INTJ'):
            self.dscrtn(0,9,mbti_path)
        elif(self.mbti=='INTP'):
            self.dscrtn(10,20,mbti_path)
        elif(self.mbti=='ENTJ'):
            self.dscrtn(21,29,mbti_path)
        elif(self.mbti=='ENTP'):
            self.dscrtn(30,39,mbti_path)
        elif(self.mbti=='INFJ'):
            self.dscrtn(40,48,mbti_path)
        elif(self.mbti=='INFP'):
            self.dscrtn(49,57,mbti_path)
        elif(self.mbti=='ENFJ'):
            self.dscrtn(58,65,mbti_path)
        elif(self.mbti=='ENFP'):
            self.dscrtn(66,74,mbti_path)
        elif(self.mbti=='ISTJ'):
            self.dscrtn(75,83,mbti_path)
        elif(self.mbti=='ISFJ'):
            self.dscrtn(84,91,mbti_path)
        elif(self.mbti=='ESTJ'):
            self.dscrtn(92,99,mbti_path)
        elif(self.mbti=='ESFJ'):
            self.dscrtn(100,107,mbti_path)
        elif(self.mbti=='ISTP'):
            self.dscrtn(108,115,mbti_path)
        elif(self.mbti=='ISFP'):
            self.dscrtn(116,123,mbti_path)
        elif(self.mbti=='ESTP'):
            self.dscrtn(124,131,mbti_path)
        elif(self.mbti=='ESFP'):
            self.dscrtn(132,139,mbti_path)
        reset_path = os.path.join(self.IMAGE_DIR, "Home.jpg")
        original_reset= Image.open(reset_path)
        resize_reset=original_reset.resize((45,45))
        image_reset=ImageTk.PhotoImage(resize_reset)
        reset=tk.Button(self.tab1,text='Home',fg='#3399CC',image=image_reset,cursor='hand2',compound="top",relief="flat",bg='#003366',command=self.Change2)
        reset.image=image_reset
        reset.pack(pady=10)
    def instrctn(self):
        self.Remove(self.tab1)
        wlcm=tk.Label(self.tab1,text="Welcome to MBTI assessment",font=("Cooper Black",20),fg='white',bg='#003366')
        wlcm.pack(pady=5)
        ins=ttk.Label(
            self.tab1,
            text='''Rate the given statements in the range of 1-5.
1 being \'Strongly Disagree\' and 5 being \'Strongly Agree\'.''',
            style='TLabel'
        )
        ins.pack(pady=15)
        ptest_path = os.path.join(self.IMAGE_DIR, "proceed.jpg")
        original_ptest= Image.open(ptest_path)
        resize_ptest=original_ptest.resize((120,36))
        image_ptest=ImageTk.PhotoImage(resize_ptest)
        ptest_image=tk.Button(self.tab1,image=image_ptest,cursor='hand2',relief="flat",bg='#003366',command=self.ttest)
        ptest_image.image=image_ptest
        ptest_image.pack(pady=10)
        self.Back(self.Change2,self.tab1)
    def kh(self):
        self.notebook.select(self.tab2)
    def generate_share_image(self):
        fig = Figure(figsize=(8, 6), dpi=150)
        ax_text = fig.add_subplot(111)
        ax_text.set_xticks([]); ax_text.set_yticks([]) 

        trait_data = [
            ("Introversion/Extroversion", self.dperie, '#0080FF'),
            ("Intuition/Sensing", self.dperns, '#CCCC00'),
            ("Thinking/Feeling", self.dpertf, '#2E9A2E'),
            ("Judging/Perceiving", self.dperjp, 'purple') 
    ]
 
        y_text = 0.85 
        y_graph = 0.70
   
        ax_text.text(0.05, 0.93, f"MBTI:{self.mbti}", fontsize=20, weight='bold')
        
    
        for label, percent_val, color_code in trait_data:
    
            ax_text.text(0.05, y_text, label, fontsize=12)

            ax_text.text(0.85, y_text, f"{percent_val:.1f}%", fontsize=10, weight='bold')

            graph_ax = fig.add_axes([0.05, y_graph, 0.90, 0.03]) 

            graph_ax.plot([0, percent_val], [0.5, 0.5], color=color_code, linewidth=10)
            graph_ax.plot([percent_val, 100], [0.5, 0.5], color='#CCCCCC', linewidth=10)
        
            graph_ax.set_xlim(0, 100); graph_ax.set_ylim(0, 1)
            graph_ax.set_xticks([]); graph_ax.set_yticks([])

            y_text -= 0.2 
            y_graph -= 0.15 

        filename = f"MBTI_Result_{self.usnm}_{self.srno}.pdf"
        filepath = os.path.join(os.getcwd(), filename)
        fig.savefig(filepath, format='pdf')
        return filepath
    def download_result_card(self, temp_filepath):
        save_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files","*.pdf"),("All files", "*.*")],
            initialfile=f"MBTI_Result_{self.usnm}_{self.srno}.pdf",
            title="Save Your MBTI Result Card"
        )
    
        if save_path:
            try:
                shutil.copy(temp_filepath, save_path)
                messagebox.showinfo("Success", f"Result card saved to:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {e}")
    def handle_download_click(self):
        if GLOBAL_APP_INSTANCE:
        
            filepath = GLOBAL_APP_INSTANCE.generate_share_image()
       
            GLOBAL_APP_INSTANCE.download_result_card(filepath)
        else:
            messagebox.showerror("Initialization Error", "Application is not ready yet.")
        pass
    def display_results(self):
        self.Remove(self.tab1)
        
        cg=self.conn.cursor()
        if self.ie>0:
            en='I'
            eno='E'
            self.perie=(self.ie+10)*5
        else:
            en='E'
            eno='I'
            self.perie=(10-self.ie)*5
        if self.ns>0:
            mi='N'
            mio='S'
            self.perns=(self.ns+10)*5
        else:
            mi='S'
            mio='N'
            self.perns=(10-self.ns)*5
        if self.tf>0:
            na='T'
            nao='F'
            self.pertf=(self.tf+10)*5
        else:
            na='F'
            nao='T'
            self.pertf=(10-self.tf)*5
        if self.jp>0:
            ta='P'
            tao='J'
            self.perjp=(self.jp+10)*5
        else:
            ta='J'
            tao='P'
            self.perjp=(10-self.jp)*5
        
        self.mbti = en + mi + na + ta
        current_datetime = datetime.datetime.now()
        formatted_datetime = current_datetime.strftime("Date:-"+" %Y-%m-%d  "+"Time:-"+" %H:%M:%S")
        cg.execute("SELECT max(Srno) FROM results where Username=%s",(self.usnm,))
        rst=cg.fetchone()[0]
        if rst is None:
            self.srno=1
            cg.execute("INSERT INTO results VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(self.usnm,self.mbti,self.mbti[0],self.perie,self.mbti[1],self.perns,self.mbti[2],self.pertf,self.mbti[3],self.perjp,1,formatted_datetime))
            cg.execute("INSERT INTO defaults VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(self.usnm,self.mbti,en,self.perie,mi,self.perns,na,self.pertf,ta,self.perjp))
            self.conn.commit()
        else:
            self.srno=rst+1
            cg.execute("INSERT INTO results VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(self.usnm,self.mbti,self.mbti[0],self.perie,self.mbti[1],self.perns,self.mbti[2],self.pertf,self.mbti[3],self.perjp,rst+1,formatted_datetime))
            cg.execute("UPDATE defaults set MBTI=%s , D_IE=%s , D_per_IE=%s , D_NS=%s , D_per_NS=%s , D_TF=%s , D_per_TF=%s , D_JP=%s , D_per_JP=%s WHERE Username=%s",(self.mbti,self.mbti[0],self.perie,self.mbti[1],self.perns,self.mbti[2],self.pertf,self.mbti[3],self.perjp,self.usnm)) 
            self.conn.commit()
        self.dmbti=self.mbti
        self.den=self.mbti[0]
        self.dmi=self.mbti[1]
        self.dna=self.mbti[2]
        self.dta=self.mbti[3]
        self.dperie=self.perie
        self.dperns=self.perns
        self.dpertf=self.pertf
        self.dperjp=self.perjp
        rst=cg.fetchall()
        mbti_path = os.path.join(self.IMAGE_DIR, "logo2.jpg")
        original_logo= Image.open(mbti_path)
        resize_logo=original_logo.resize((50,50))
        image_logo=ImageTk.PhotoImage(resize_logo)
        logo=ttk.Label(self.tab1,image=image_logo,style='TLabel')
        logo.image=image_logo
        logo.pack(pady=5)
        result = ttk.Label(self.tab1, text="Your MBTI type is:-",style='TLabel')
        result.pack(pady=5)
        shre= ttk.Label(self.tab1,text=self.mbti,style='Header.TLabel')
        shre.pack(pady=10)
        self.graph(self.usnm,self.tab1)
        frameh=ttk.Frame(self.tab1,style='TFrame')
        frameh.pack(fill="x")
        ttk.Label(frameh,text='Want to understand your MBTI result better?',style='TLabel').pack(pady=5,padx=20,side=tk.LEFT)
        howc_path = os.path.join(self.IMAGE_DIR, "clhr.jpg")
        original_howc= Image.open(howc_path)
        resize_howc=original_howc.resize((60,18))
        image_howc=ImageTk.PhotoImage(resize_howc)
        howc=tk.Button(frameh,image=image_howc,cursor='hand2',relief="flat",bg='#003366',command=self.kh)
        howc.image=image_howc
        howc.pack(padx=20,side=tk.RIGHT)
        framesave=ttk.Frame(self.tab1,style='TFrame')
        framesave.pack(pady=5,fill="x")
        download_path = os.path.join(self.IMAGE_DIR, "download.jpg")
        original_download= Image.open(download_path)
        resize_download=original_download.resize((120,36))
        image_download=ImageTk.PhotoImage(resize_download)
        download_btn = tk.Button(self.tab1,image=image_download,cursor='hand2',relief="flat",bg='#003366', command=self.handle_download_click)
        download_btn.image=image_download
        download_btn.pack(pady=5)
        save_path = os.path.join(self.IMAGE_DIR, "lnmr.jpg")
        original_save= Image.open(save_path)
        resize_save=original_save.resize((120,36))
        image_save=ImageTk.PhotoImage(resize_save)
        save=tk.Button(framesave,image=image_save,cursor='hand2',relief="flat",bg='#003366',command=self.description)
        save.image=image_save
        save.pack(pady=5)
        
#### Profile ####
    def profile(self):
        self.Remove(self.tab1)
        self.c.execute("select * from user where Username=%s",(self.usnm,))
        details=self.c.fetchall()
        self.email=details[0][2]
        vpro_path = os.path.join(self.IMAGE_DIR, "vpro.jpg")
        original_vinfo= Image.open(vpro_path)
        resize_vinfo=original_vinfo.resize((150,45))
        image_vinfo=ImageTk.PhotoImage(resize_vinfo)
        vinfo=tk.Button(self.tab1,image=image_vinfo,cursor='hand2',relief="flat",bg='#003366',command=lambda: self.vpro(self.usnm,self.tab1,self.profile))
        vinfo.image=image_vinfo
        vinfo.pack(pady=10)
        rname_path = os.path.join(self.IMAGE_DIR, "rename.jpg")
        original_rname= Image.open(rname_path)
        resize_rname=original_rname.resize((150,45))
        image_rname=ImageTk.PhotoImage(resize_rname)
        rname=tk.Button(self.tab1,image=image_rname,cursor='hand2',relief="flat",bg='#003366',command=lambda change=2: self.opass(change))
        rname.image=image_rname
        rname.pack(pady=5)
        cpass_path = os.path.join(self.IMAGE_DIR, "cpass.jpg")
        original_cpass= Image.open(cpass_path)
        resize_cpass=original_cpass.resize((150,45))
        image_cpass=ImageTk.PhotoImage(resize_cpass)
        cpass=tk.Button(self.tab1,image=image_cpass,cursor='hand2',relief="flat",bg='#003366',font=14,command=lambda change=1: self.opass(change))
        cpass.image=image_cpass
        cpass.pack(pady=5)
        ename_path = os.path.join(self.IMAGE_DIR, "cemail.jpg")
        original_ename= Image.open(ename_path)
        resize_ename=original_ename.resize((150,45))
        image_ename=ImageTk.PhotoImage(resize_ename)
        ename=tk.Button(self.tab1,image=image_ename,cursor='hand2',relief="flat",bg='#003366',command=lambda change=3: self.opass(change))
        ename.image=image_ename
        ename.pack(pady=5)
        delacc_path = os.path.join(self.IMAGE_DIR, "delacc.jpg")
        original_dacc= Image.open(delacc_path)
        resize_dacc=original_dacc.resize((150,45))
        image_dacc=ImageTk.PhotoImage(resize_dacc)
        dacc=tk.Button(self.tab1,image=image_dacc,cursor='hand2',relief="flat",bg='#003366',font=14,command=self.dlacc)
        dacc.image=image_dacc
        dacc.pack(pady=5)
        lgout_path = os.path.join(self.IMAGE_DIR, "lgout.jpg")
        original_logout= Image.open(lgout_path)
        resize_logout=original_logout.resize((150,45))
        image_logout=ImageTk.PhotoImage(resize_logout)
        logout=tk.Button(self.tab1,image=image_logout,cursor='hand2',relief="flat",bg='#003366',command=self.Login)
        logout.image=image_logout
        logout.pack(pady=5)
        self.Back(self.Change2,self.tab1)
        
#### Graph ####
    def graph(self, urnm, tab):
        cg = self.conn.cursor()
        cg.execute("SELECT * FROM defaults where Username=%s", (urnm,))
        details = cg.fetchall()
        if details == []:
            messagebox.showinfo('', 'Test not taken yet')
            return
        row = details[0]
        ie_char = row[2]      
        ie_percent = row[3]
        ns_char = row[4]     
        ns_percent = row[5]
        tf_char = row[6]     
        tf_percent = row[7]
        jp_char = row[8]      
        jp_percent = row[9]

        ie_opp = 'E' if ie_char == 'I' else 'I'
        ns_opp = 'S' if ns_char == 'N' else 'N'
        tf_opp = 'F' if tf_char == 'T' else 'T'
        jp_opp = 'P' if jp_char == 'J' else 'J'

        framesp = ttk.Frame(tab, style='TFrame')
        framesp.pack()

    
        frameie = ttk.Frame(framesp, style='TFrame')
        frameie.pack(pady=5)
        percentie = ttk.Label(frameie, text=f"{ie_char}:-{ie_percent}%", style='TLabel')
        percentie.pack(padx=20, side=tk.LEFT)
        ens = ttk.Label(frameie, text=ie_char, style='TLabel')
        ens.pack(side=tk.RIGHT)
        figie = Figure(figsize=(2, 0.5))
        axie = figie.add_subplot(111)
        axie.plot([0, ie_percent], [1, 1], color='#0080FF', linewidth=5)
        axie.plot([ie_percent, 100], [1, 1], color='#CCCCCC', linewidth=5)
        axie.set_xlim(0, 100)
        axie.set_ylim(0, 2)
        axie.set_yticks([])
        axie.set_xticks([])
        canvasie = FigureCanvasTkAgg(figie, master=frameie)
        canvasie.draw()
        canvasie.get_tk_widget().pack(side=tk.RIGHT)
        enos = ttk.Label(frameie, text=ie_opp, style='TLabel')
        enos.pack(side=tk.RIGHT)

    
        framens = ttk.Frame(framesp, style='TFrame')
        framens.pack(pady=5)
        percentns = ttk.Label(framens, text=f"{ns_char}:-{ns_percent}%", style='TLabel')
        percentns.pack(padx=20, pady=5, side=tk.LEFT)
        mis = ttk.Label(framens, text=ns_char, style='TLabel')
        mis.pack(side=tk.RIGHT)
        figns = Figure(figsize=(2, 0.5))
        axns = figns.add_subplot(111)
        axns.plot([0, ns_percent], [1, 1], color='#CCCC00', linewidth=5)
        axns.plot([ns_percent, 100], [1, 1], color='#CCCCCC', linewidth=5)
        axns.set_xlim(0, 100)
        axns.set_ylim(0, 2)
        axns.set_yticks([])
        axns.set_xticks([])
        canvasns = FigureCanvasTkAgg(figns, master=framens)
        canvasns.draw()
        canvasns.get_tk_widget().pack(side=tk.RIGHT)
        mios = ttk.Label(framens, text=ns_opp, style='TLabel')
        mios.pack(side=tk.RIGHT)

   
        frametf = ttk.Frame(framesp, style='TFrame')
        frametf.pack(pady=5)
        percenttf = ttk.Label(frametf, text=f"{tf_char}:-{tf_percent}%", style='TLabel')
        percenttf.pack(padx=20, pady=5, side=tk.LEFT)
        nas = ttk.Label(frametf, text=tf_char, style='TLabel')
        nas.pack(side=tk.RIGHT)
        figtf = Figure(figsize=(2, 0.5))
        axtf = figtf.add_subplot(111)
        axtf.plot([0, tf_percent], [1, 1], color='#2E9A2E', linewidth=5)
        axtf.plot([tf_percent, 100], [1, 1], color='#CCCCCC', linewidth=5)
        axtf.set_xlim(0, 100)
        axtf.set_ylim(0, 2)
        axtf.set_yticks([])
        axtf.set_xticks([])
        canvastf = FigureCanvasTkAgg(figtf, master=frametf)
        canvastf.draw()
        canvastf.get_tk_widget().pack(side=tk.RIGHT)
        naos = ttk.Label(frametf, text=tf_opp, style='TLabel')
        naos.pack(side=tk.RIGHT)

        framejp = ttk.Frame(framesp, style='TFrame')
        framejp.pack(pady=5)
        percentjp = ttk.Label(framejp, text=f"{jp_char}:-{jp_percent}%", style='TLabel')
        percentjp.pack(padx=20, pady=5, side=tk.LEFT)
        tas = ttk.Label(framejp, text=jp_char, style='TLabel')
        tas.pack(side=tk.RIGHT)
        figjp = Figure(figsize=(2, 0.5))
        axjp = figjp.add_subplot(111)
        axjp.plot([0, jp_percent], [1, 1], color='purple', linewidth=5)
        axjp.plot([jp_percent, 100], [1, 1], color='#CCCCCC', linewidth=5)
        axjp.set_xlim(0, 100)
        axjp.set_ylim(0, 2)
        axjp.set_yticks([])
        axjp.set_xticks([])
        canvasjp = FigureCanvasTkAgg(figjp, master=framejp)
        canvasjp.draw()
        canvasjp.get_tk_widget().pack(side=tk.RIGHT)
        taos = ttk.Label(framejp, text=jp_opp, style='TLabel')
        taos.pack(side=tk.RIGHT)
        
#### Compare ####
    def compg(self,urnm,tab):
        self.Remove(tab)
        ttk.Label(tab,text='Enter username you want to compare with:',style='TLabel').pack(pady=10)
        srh=ttk.Entry(tab,style='TEntry')
        srh.pack(pady=10)
        
        def compare(profile,opposition):
            self.Remove(tab)
            
            cv=self.conn.cursor()
            cv.execute("SELECT * FROM defaults where Username=%s",(opposition,))
            details2=cv.fetchall()
            cv.execute("SELECT * FROM defaults where Username=%s",(profile,))
            details1=cv.fetchall()
            if details2!=[]:
                self.Remove(tab)
                ttk.Label(tab,text=f'{profile} vs {opposition}',style='Header.TLabel').pack(pady=10)
                def converter(details,var,num):
                    if details[0][num-1]==var:
                        en=details[0][num]
                        return en
                    else:
                        en=100-details[0][num]
                        return en
                die1=converter(details1,'I',3)
                die2=converter(details2,'I',3)
                if die1>die2:
                    gie=die1
                    sie=die2
                else:
                    sie=die1
                    gie=die2
                
                framesp=ttk.Frame(tab,style='TFrame')
                framesp.pack()
                frameie=ttk.Frame(framesp,style='TFrame')
                frameie.pack(fill="x",pady=5)
                ens=ttk.Label(frameie,text='I',style='TLabel')
                ens.pack(side=tk.RIGHT)
                figie = Figure(figsize=(2, 0.5))
                axie = figie.add_subplot(111)
                axie.plot([0, sie], [1, 1], color='#cccccc', linewidth=5)
                axie.plot([sie, gie], [1, 1], color='#0080FF', linewidth=5)
                axie.plot([gie, 100], [1, 1], color='#cccccc', linewidth=5)
                axie.set_xlim(0, 100)
                axie.set_ylim(0, 2)
                axie.set_yticks([])
                axie.set_xticks([])
                canvasie = FigureCanvasTkAgg(figie, master=frameie)
                canvasie.draw()
                canvasie.get_tk_widget().pack(side=tk.RIGHT)
                enos=ttk.Label(frameie,text='E',style='TLabel')
                enos.pack(side=tk.RIGHT)
                dns1=converter(details1,'N',5)
                dns2=converter(details2,'N',5)
                if dns1>dns2:
                    gns=dns1
                    sns=dns2
                else:
                    sns=dns1
                    gns=dns2
                frameie=ttk.Frame(framesp,style='TFrame')
                frameie.pack(fill="x",pady=5)
                ens=ttk.Label(frameie,text='N',style='TLabel')
                ens.pack(side=tk.RIGHT)
                figie = Figure(figsize=(2, 0.5))
                axie = figie.add_subplot(111)
                axie.plot([0, sns], [1, 1], color='#cccccc', linewidth=5)
                axie.plot([sns, gns], [1, 1], color='#cccc00', linewidth=5)
                axie.plot([gns, 100], [1, 1], color='#cccccc', linewidth=5)
                axie.set_xlim(0, 100)
                axie.set_ylim(0, 2)
                axie.set_yticks([])
                axie.set_xticks([])
                canvasie = FigureCanvasTkAgg(figie, master=frameie)
                canvasie.draw()
                canvasie.get_tk_widget().pack(side=tk.RIGHT)
                enos=ttk.Label(frameie,text='S',style='TLabel')
                enos.pack(side=tk.RIGHT)
                dtf1=converter(details1,'T',7)
                dtf2=converter(details2,'T',7)
                if dtf1>dtf2:
                    gtf=dtf1
                    stf=dtf2
                else:
                    stf=dtf1
                    gtf=dtf2
                frameie=ttk.Frame(framesp,style='TFrame')
                frameie.pack(fill="x",pady=5)
                ens=ttk.Label(frameie,text='T',style='TLabel')
                ens.pack(side=tk.RIGHT)
                figie = Figure(figsize=(2, 0.5))
                axie = figie.add_subplot(111)
                axie.plot([0, stf], [1, 1], color='#cccccc', linewidth=5)
                axie.plot([stf, gtf], [1, 1], color='#2e9a2e', linewidth=5)
                axie.plot([gtf, 100], [1, 1], color='#cccccc', linewidth=5)
                axie.set_xlim(0, 100)
                axie.set_ylim(0, 2)
                axie.set_yticks([])
                axie.set_xticks([])
                canvasie = FigureCanvasTkAgg(figie, master=frameie)
                canvasie.draw()
                canvasie.get_tk_widget().pack(side=tk.RIGHT)
                enos=ttk.Label(frameie,text='F',style='TLabel')
                enos.pack(side=tk.RIGHT)
                djp1=converter(details1,'P',9)
                djp2=converter(details2,'P',9)
                if djp1>djp2:
                    gjp=djp1
                    sjp=djp2
                else:
                    sjp=djp1
                    gjp=djp2
                frameie=ttk.Frame(framesp,style='TFrame')
                frameie.pack(fill="x",pady=5)
                ens=ttk.Label(frameie,text='P',style='TLabel')
                ens.pack(side=tk.RIGHT)
                figie = Figure(figsize=(2, 0.5))
                axie = figie.add_subplot(111)
                axie.plot([0, sjp], [1, 1], color='#cccccc', linewidth=5)
                axie.plot([sjp, gjp], [1, 1], color='purple', linewidth=5)
                axie.plot([gjp, 100], [1, 1], color='#cccccc', linewidth=5)
                axie.set_xlim(0, 100)
                axie.set_ylim(0, 2)
                axie.set_yticks([])
                axie.set_xticks([])
                canvasie = FigureCanvasTkAgg(figie, master=frameie)
                canvasie.draw()
                canvasie.get_tk_widget().pack(side=tk.RIGHT)
                enos=ttk.Label(frameie,text='J',style='TLabel')
                enos.pack(side=tk.RIGHT)
                ttk.Label(tab,text='Note: The shaded region are the difference between the two user\nin terms of each trait',font=5,style='TLabel').pack(pady=2)
                self.Back(self.friends,tab)
            else:
                messagebox.showinfo('Not found','No such username found')
        howc_path = os.path.join(self.IMAGE_DIR, "clhr.jpg")
        original_howc= Image.open(howc_path)
        resize_howc=original_howc.resize((60,18))
        image_howc=ImageTk.PhotoImage(resize_howc)
        howc=tk.Button(tab,image=image_howc,cursor='hand2',relief="flat",bg='#003366',command=lambda : compare(urnm,srh.get()))
        howc.image=image_howc
        howc.pack(pady=5)
        self.Back(self.friends,tab)
        
#### View Profile ####
    def vpro(self,urnm,tab,com):
        self.Remove(tab)
        cv=self.conn.cursor()
        cv.execute("SELECT * FROM defaults")
        details=cv.fetchall()
        count=0
        for i in details:
            if i[0]==urnm:
                count+=1
        def det_mbti(urnm):
            cv=self.conn.cursor()
            cv.execute("SELECT * FROM defaults where Username=%s",(urnm,))
            details=cv.fetchall()
            umbti=details[0][1]
            return umbti
        usern=ttk.Label(tab,text=f'Username:- {urnm}',style='TLabel')
        usern.pack(pady=20)
        if count==0:
            pass
        else:
            urmbti=det_mbti(urnm)
            mbtid=ttk.Label(tab,text=f"MBTI:- {urmbti}",style='TLabel')
            mbtid.pack(pady=10)
        self.graph(urnm,tab)
        if tab==self.tab4:
            comp_path = os.path.join(self.IMAGE_DIR, "compare.jpg")
            original_comp= Image.open(comp_path)
            resize_comp=original_comp.resize((75,20))
            image_comp=ImageTk.PhotoImage(resize_comp)
            comp=tk.Button(tab,image=image_comp,cursor='hand2',relief="flat",bg='#003366',command=lambda :self.compg(urnm,tab))
            comp.image=image_comp
            comp.pack()
        self.Back(com,tab)
        
#### Change Email ####
    def Ename(self):
        c=self.conn.cursor()
        self.Remove(self.tab1)
        self.t=2
        rnamee=ttk.Label(self.tab1,text='Enter your new Email:',style='TLabel')
        rnamee.pack(pady=5)
        rname=ttk.Entry(self.tab1,font=16,style='TEntry')
        rname.pack(pady=10)
        def chnp():
            nu=rname.get()
            c.execute("SELECT * FROM user")
            details=c.fetchall()
            if nu=='':
                messagebox.showerror('Error','Enter your new Email')
                return
            self.email=nu
            self.page(self.usnm,self.pw,self.email)
                
                
        next_path = os.path.join(self.IMAGE_DIR, "next.jpg")
        original_next= Image.open(next_path)
        resize_next=original_next.resize((45,45))
        image_next=ImageTk.PhotoImage(resize_next)
        next=tk.Button(self.tab1,image=image_next,cursor='hand2',relief="flat",bg='#003366',command=chnp)
        next.image=image_next
        next.pack(pady=10)
        self.Back(self.profile,self.tab1)
                  
#### Change Username ####
    def Rname(self):
        c=self.conn.cursor()
        self.Remove(self.tab1)
        rnamee=ttk.Label(self.tab1,text='Enter your new Username:',style='TLabel')
        rnamee.pack(pady=5)
        rname=ttk.Entry(self.tab1,font=16,style='TEntry')
        rname.pack(pady=10)
        def chnp():
            nu=rname.get()
            c.execute("SELECT * FROM user")
            details=c.fetchall()
            if nu=='':
                messagebox.showerror('Error','Enter your new Username')
            else:
                try:
                    c.execute("UPDATE user SET Username = %s WHERE Username = %s", (nu,self.usnm))
                    c.execute("UPDATE results SET Username = %s WHERE Username = %s", (nu,self.usnm))
                    c.execute("UPDATE defaults SET Username = %s WHERE Username = %s", (nu,self.usnm))
                    self.conn.commit()
                    self.usnm=nu
                    self.Remove(self.tab1)
                    def passc():
                        pass
                    uprogress = ttk.Progressbar(self.tab1, orient="horizontal", length=300, mode="determinate",style='green.Horizontal.TProgressbar')
                    uprogress.pack(pady=30)
                    def animate_progress(current_value):
                        uprogress['value'] = current_value
                        if current_value < 100:
                            self.after(500, animate_progress, current_value + 20)
                        else:
                            self.Change2()
                    animate_progress(20)
                except mysql.connector.errors.DataError:
                    messagebox.showerror('Error','Username should be of less than 10 charaters')
                except mysql.connector.errors.IntegrityError:
                    messagebox.showerror('Error','Username already exists')
                
        next_path = os.path.join(self.IMAGE_DIR, "next.jpg")
        original_next= Image.open(next_path)
        resize_next=original_next.resize((45,45))
        image_next=ImageTk.PhotoImage(resize_next)
        next=tk.Button(self.tab1,image=image_next,cursor='hand2',relief="flat",bg='#003366',command=chnp)
        next.image=image_next
        next.pack(pady=10)
        self.Back(self.profile,self.tab1)
        
#### Change Password ####
    def opass(self,change):
        c=self.conn.cursor()
        self.Remove(self.tab1)
        opasse=ttk.Label(self.tab1,text='Enter your current password:',style='TLabel')
        opasse.pack(pady=5)
        opass=ttk.Entry(self.tab1,font=16,style='TEntry',show='*')
        opass.pack(pady=10)
        def check():
            op=opass.get()
            password_bytes =op.encode('utf-8')
            stored_hash_bytes=self.pw.encode('utf-8')
            if bcrypt.checkpw(password_bytes, stored_hash_bytes):
                if change==1:
                    self.npass(1)
                elif change==2:
                    self.Rname()
                elif change==3:
                    self.Ename()
                    
            elif op=='':
                messagebox.showinfo('','Fill your current password')
            else:
                messagebox.showerror('Error','Password is incorrect')
        next_path = os.path.join(self.IMAGE_DIR, "next.jpg")
        original_next= Image.open(next_path)
        resize_next=original_next.resize((45,45))
        image_next=ImageTk.PhotoImage(resize_next)
        next=tk.Button(self.tab1,image=image_next,cursor='hand2',relief="flat",bg='#003366',command=check)
        next.image=image_next
        next.pack(pady=10)
        self.Back(self.profile,self.tab1)
    def npass(self,decider):
        c=self.conn.cursor()
        self.Remove(self.tab1)
        npasse=ttk.Label(self.tab1,text='Enter your new password:',style='TLabel')
        npasse.pack(pady=5)
        npass=ttk.Entry(self.tab1,font=16,style='TEntry')
        npass.pack(pady=10)
        def chnp():
            np=npass.get()
            password_bytes = np.encode('utf-8')
            hashed_password_bytes = bcrypt.hashpw(password_bytes, bcrypt.gensalt(12))
            hashed_password_str = hashed_password_bytes.decode('utf-8')
            if np=='':
                messagebox.showinfo('','Fill your new password')
            else:
                try:
                    c.execute("UPDATE user SET Password = %s WHERE Username = %s", (hashed_password_str,self.usnm))
                    self.conn.commit()
                
                    self.pw=hashed_password_str
                    self.Remove(self.tab1)
                    def passc():
                        pass
                    uprogress = ttk.Progressbar(self.tab1, orient="horizontal", length=300, mode="determinate",style='green.Horizontal.TProgressbar')
                    uprogress.pack(pady=30)
                    def animate_progress(current_value):
                        uprogress['value'] = current_value
                        if current_value < 100:
                            self.after(500, animate_progress, current_value + 20)
                        else:
                            if decider==1:
                                self.Change2()
                            elif decider==2:
                                self.Login()
                    animate_progress(20)
                except mysql.connector.errors.DataError:
                    messagebox.showerror('Error','Username should be of less than 10 charaters')
        next_path = os.path.join(self.IMAGE_DIR, "next.jpg")
        original_next= Image.open(next_path)
        resize_next=original_next.resize((45,45))
        image_next=ImageTk.PhotoImage(resize_next)
        next=tk.Button(self.tab1,image=image_next,cursor='hand2',relief="flat",bg='#003366',command=chnp)
        next.image=image_next
        next.pack(pady=10)
        self.Back(self.profile,self.tab1)
        
#### Delete Account ####
    def dlacc(self):
        self.Remove(self.tab1)
        def dlt():
            c=self.conn.cursor()
            c.execute("DELETE FROM user WHERE Username = %s",(self.usnm,))
            c.execute("DELETE FROM results WHERE Username = %s",(self.usnm,))
            c.execute("DELETE FROM defaults WHERE Username = %s",(self.usnm,))
            self.conn.commit()
            self.Login()
        askd=ttk.Label(self.tab1,text='Do you really want to delete the account?',style='TLabel')
        askd.pack(pady=20)
        yorn=ttk.Frame(self.tab1,style='TFrame')
        yorn.pack(pady=10)
        yes_path = os.path.join(self.IMAGE_DIR, "yes.jpg")
        original_yes= Image.open(yes_path)
        resize_yes=original_yes.resize((90,80))
        image_yes=ImageTk.PhotoImage(resize_yes)
        yes=tk.Button(yorn,image=image_yes,cursor='hand2',relief="flat",bg='#003366',command=dlt)
        yes.image=image_yes
        yes.pack(side=tk.LEFT,padx=20)
        no_path = os.path.join(self.IMAGE_DIR, "no.jpg")
        original_no= Image.open(no_path)
        resize_no=original_no.resize((90,80))
        image_no=ImageTk.PhotoImage(resize_no)
        no=tk.Button(yorn,image=image_no,cursor='hand2',relief="flat",bg='#003366',command=self.profile)
        no.image=image_no
        no.pack(side=tk.LEFT,padx=20)
        
#### History ####
    def history(self):
        ch=self.conn.cursor()
        self.Remove(self.tab1)
        frame = ttk.Frame(self.tab1,style='TFrame')
        frame.pack(fill="both", expand=True)
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")
        canvas = tk.Canvas(frame, yscrollcommand=scrollbar.set,bg='#003366')
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=canvas.yview)
        inner_frame = tk.Frame(canvas,bg='#003366')
        canvas.create_window((0, 0), window=inner_frame, anchor='nw')
        ch.execute("SELECT * FROM results WHERE Username = %s ORDER BY Datetime DESC", (self.usnm,))
        allres=ch.fetchall()
        for i in allres:
            def delres(res):
                ch=self.conn.cursor()
                ch.execute("DELETE FROM results WHERE Username=%s AND Srno = %s",(res[0],res[10]))
                self.conn.commit() 

                ch.execute("SELECT * FROM results WHERE Username = %s", (res[0],))
                remaining_results = ch.fetchall()

                if not remaining_results:
                    ch.execute("DELETE FROM defaults WHERE Username = %s", (res[0],))
                    self.conn.commit()
                else:
                    ch.execute("SELECT * FROM results WHERE Username = %s ORDER BY Srno DESC LIMIT 1", (res[0],))
                    latest_record = ch.fetchone()
                    
                    if latest_record:
                        ch.execute("""
                            UPDATE defaults SET MBTI=%s, D_IE=%s, D_per_IE=%s, D_NS=%s, D_per_NS=%s, 
                            D_TF=%s, D_per_TF=%s, D_JP=%s, D_per_JP=%s WHERE Username=%s
                        """, (
                            latest_record[1], latest_record[2], latest_record[3], latest_record[4], latest_record[5],
                            latest_record[6], latest_record[7], latest_record[8], latest_record[9], 
                            res[0] 
                        ))
                        self.conn.commit()
                uprogress = ttk.Progressbar(self.tab1, orient="horizontal", length=300, mode="determinate",style='green.Horizontal.TProgressbar')
                uprogress.pack(pady=5)
                def animate_progress(current_value):
                    uprogress['value'] = current_value
                    if current_value < 100:
                        self.after(500, animate_progress, current_value + 20)
                    else:
                        uprogress.destroy()
                        self.history()
                animate_progress(20)
                    
            def srd(res):
                self.dmbti=res[1]
                self.den=res[2]
                self.dperie=res[3]
                self.dmi=res[4]
                self.dperns=res[5]
                self.dna=res[6]
                self.dpertf=res[7]
                self.dta=res[8]
                self.dperjp=res[9]
                
                uprogress = ttk.Progressbar(self.tab1, orient="horizontal", length=300, mode="determinate",style='green.Horizontal.TProgressbar')
                uprogress.pack(pady=5)
                def animate_progress(current_value):
                    uprogress['value'] = current_value
                    if current_value < 100:
                        self.after(500, animate_progress, current_value + 20)
                    else:
                        uprogress.destroy()
                        self.history()
                animate_progress(20)
                ch.execute("UPDATE defaults set MBTI=%s, D_IE=%s , D_per_IE=%s  ,D_NS=%s , D_per_NS=%s ,D_TF=%s , D_per_TF=%s ,D_JP=%s , D_per_JP=%s WHERE Username=%s",(self.dmbti,self.den,self.dperie,self.dmi,self.dperns,self.dna,self.dpertf,self.dta,self.dperjp,self.usnm))
                self.conn.commit()
            
            hisf=ttk.Frame(inner_frame,style='TFrame')
            hisf.pack(pady=5,padx=5)
            tfr=ttk.Frame(hisf,style='TFrame')
            tfr.pack(padx=10)
            Mbti=ttk.Label(tfr,text=i[1],style='TLabel')
            Mbti.pack(padx=2,side=tk.LEFT)
            anly=ttk.Label(tfr,
                        text=str(i[2])+ ":-" + str(i[3])+ "% ," + "\n" +
                    str(i[4]) + ":-" + str(i[5])+ "% ," + "\n" +
                    str(i[6]) + ":-" + str(i[7])+ "% ," + "\n" +
                    str(i[8]) + ":-" + str(i[9])+ "%",
                        style='TLabel',
                        )
            anly.pack(padx=10)
            dfr=ttk.Frame(hisf,style='TFrame')
            dfr.pack(pady=2)
            #8BC34A
            dlrst=tk.Button(dfr,text='Delete',bg='red',command=lambda record=i: delres(record))
            dlrst.pack(pady=2, padx=10,side=tk.LEFT)
            tk.Button(dfr,text='Set as Default',bg='#FFC107',command=lambda record=i: srd(record)).pack(side=tk.LEFT,padx=10)
            tifr=ttk.Frame(hisf,style='TFrame')
            tifr.pack(pady=2)
            ttk.Label(tifr,text=i[-1],style='TLabel').pack(side=tk.BOTTOM)
            ttk.Label(inner_frame,text='-'*40,style='TLabel').pack(pady=5)
        inner_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))
        self.Back(self.Change2,self.tab1)
        
#### Exit ####
    def exitc(self):
        self.destroy()
    
        
        
    
if __name__ == "__main__":
    app = MBTIApp()
    GLOBAL_APP_INSTANCE = app
    app.mainloop()

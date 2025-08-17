#!/usr/bin/env python3
import os, sys, json
#import time
from tkinter import *
from tkinter import ttk, filedialog, messagebox
import subprocess
import shutil
from send2trash import send2trash
import psutil
import webbrowser
import logging
from PIL import ImageTk, Image

# Logging setup
LOG_FILE = "activity_pm.log"
logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format='%(asctime)s - %(message)s')
logging.getLogger('fsspec.implementations.sftp').setLevel(logging.CRITICAL+1)

root = Tk()

# Main Frame
frame = Frame(root, height=800, width=700, bd=3, relief=RIDGE)
frame.grid()

# Sub Frame for Play, Prev, Next Buttons
frame1 = Frame(frame, height=50, width=500, bd=3, relief=GROOVE)
frame1.grid(row=0, column=0, columnspan=2, sticky=NW)

# For Listbox, Progressbar, MoveDir Checkbox, Undo Button
frame2 = Frame(frame, height=300, width=400, bd=3, relief=GROOVE)
frame2.grid(row=1, column=0, sticky=N)

# For Right side Buttons
frame3 = Frame(frame, height=300, width=100, bd=3, relief=SUNKEN)
frame3.grid(row=0, column=1, rowspan=2, sticky=N)

# For Right side Buttons
frame4 = Frame(frame, height=300, width=100, bd=3, relief=GROOVE)
frame4.grid(row=0, column=2, rowspan=2, sticky=N)

# Image Panel
filedelta = 'icon.png'
THUMB_SIZE = (800, 850)  # fixed size for display

def imgthumb(filepath, max_size=THUMB_SIZE):
    """Load an image or fallback to failed.png, resize with aspect ratio, pad to fixed size."""
    if not os.path.isfile(filepath):
        filepath = 'failed.png'
    try:
        img = Image.open(filepath)
    except Exception:
        img = Image.open('failed.png')

    # Maintain aspect ratio but pad with white/transparent background to fixed size
    img.thumbnail(max_size, Image.LANCZOS)
    bg = Image.new("RGB", max_size, (255, 255, 255))  # white background
    img_x = (max_size[0] - img.width) // 2
    img_y = (max_size[1] - img.height) // 2
    bg.paste(img, (img_x, img_y))
    return ImageTk.PhotoImage(bg)

# Initial thumbnail
img = imgthumb(filedelta)
panel = Label(frame2, image=img, compound='top', width=THUMB_SIZE[0], height=THUMB_SIZE[1])
panel.image = img  # keep reference
panel.grid(row=0, column=0, columnspan=3, sticky=W)

'''
if ff:
    if size > 1024*1024:
        sz = str(round(size/(1024*1024),2)) + 'MB'
    else:
        sz = str(round(size/(1024),2)) + 'kb'
    exif = str(dim[0]) + 'x' + str(dim[1]) + ' - ' + sz
    panel = Label(second_frame, text=exif, image=img, compound='top')
else:
    panel = Label(second_frame, text='not found', image=img, compound='top')
'''

# Statusbar
#statusbar = Label(frame, anchor=W, text="Ready.." )
#statusbar.grid(row=2, column=0, columnspan=3, sticky=W)

# Frame to hold both the statusbar and image info labels
bottom_frame = Frame(root, relief=RIDGE, bd=2)
bottom_frame.grid(row=99, column=0, columnspan=3, sticky=EW)  # large row number to push it to bottom

# Status bar - fixed at bottom
statusbar = Label(bottom_frame, anchor=W, text="Ready..", bd=1, relief=SUNKEN)
statusbar.pack(side=LEFT, fill=X, expand=True)

# File count and operation label (right side of status bar)
fileinfo_label = Label(bottom_frame, anchor=E, text="0/0", bd=1, relief=SUNKEN)
fileinfo_label.pack(side=RIGHT)

# Image info (size, dimensions, tags) - separate label below the image panel
image_info_label = Label(frame2, text="", anchor=W, justify=LEFT)
image_info_label.grid(row=1, column=0, columnspan=3, sticky=W)

# Variables
array,playlist,MODES = [],[],[]
curr = 0
loc_mem = 0
loc_mem2 = 0
browse_path = '/mnt/system/aman32/.folder/Others/Pics'

def get_image_tags(image_path):
    cmd = ["exiftool", "-j", "-XMP:Subject", "-IPTC:Keywords", "-XMP:HierarchicalSubject", image_path]
    output = subprocess.check_output(cmd, text=True)
    data = json.loads(output)[0]

    tags = set()
    for key in ["Subject", "Keywords", "HierarchicalSubject"]:
        if key in data:
            if isinstance(data[key], list):
                tags.update(data[key])
            else:
                tags.add(data[key])
    
    flat_list = sorted(tags)
    return " ".join(flat_list)
    
def filesize(file):
    size = os.path.getsize(file)
    sizeinkb = size/1000
    sizeflt = "{:.2f}".format(sizeinkb)
    return sizeflt

# Various Functions
def browse():
    global loc_mem
    try:
        global playlist, current
        playlist = []
        current = 0
        try:
            if loc_mem:
                dir = filedialog.askdirectory(parent=frame, initialdir=loc_mem, title='Please select a directory')
            else:
                dir = filedialog.askdirectory(parent=frame1, initialdir=browse_path, title='Please select a directory')
        except:
            dir = filedialog.askdirectory(parent=frame1, initialdir=os.getcwd(), title='Please select a directory')
        loc_mem = dir
        en.delete(0,END)
        en.insert(0,dir)
        for filename in os.listdir(en.get()):
                if os.path.isfile(os.path.join(en.get(), filename)):
                    playlist.append(os.path.join(en.get(), filename))
        statusbar.config(text="Total no of Files: "+str(len(playlist)))
    except FileNotFoundError:
        statusbar.config(text="Error: Directory not selected")

def openfolder():
    if en.get():
        if os.path.isdir(en.get()):
            path = 'nautilus "%s"' %en.get()
            subprocess.Popen(path, shell=True)
            statusbar.config(text="Directory opened: "+en.get())
        else:
            statusbar.config(text="Error: Directory does not exists")
    else:
        statusbar.config(text="Error: Directory not selected")

def play(delta):
    global current
    if not en.get():
        statusbar.config(text="Error: Directory not selected")
        return

    if not (0 <= current + delta < len(playlist)):
        statusbar.config(text="Info: End of Playlist")
        return

    current += delta
    file_path = playlist[current]

    if os.path.isfile(file_path):
        #statusbar.config(text='Opened file: ' + str(file_path))
        fileinfo_label.config(text=f"{current+1}/{len(playlist)} | {filesize(file_path)} kb | {get_image_tags(file_path)}")
    else:
        statusbar.config(text="Error: File not found: " + os.path.basename(file_path))

    # Always update the thumbnail
    new_img = imgthumb(file_path)
    panel.config(image=new_img)
    panel.image = new_img  # prevent GC

def move(mode):
    global orig_file
    global new_path
    if en.get():
        try:
            if os.path.isdir(mode):
                try:
                    if os.path.isfile(playlist[current]):
                        frame.config(cursor="watch")
                        frame.update()
                        shutil.move(playlist[current], mode)
                        orig_file = playlist[current]
                        new_path = mode
                        statusbar.config(text="Moved: "+(playlist[current]).split('/')[-1]+" => "+mode)
                        logging.info(f"Moved: {playlist[current]} => {mode}")
                        frame.config(cursor="")
                        play(+1)
                    else:
                        statusbar.config(text="Error: Source file does not exist: "+(playlist[current]).split('/')[-1])
                except shutil.Error:
                    statusbar.config(text="Error: "+(playlist[current]).split('/')[-1]+": already exists at destination: "+mode)
                    frame.config(cursor="")
                except FileNotFoundError:
                    statusbar.config(text="Error: File not found: "+(playlist[current]).split('/')[-1])
                    frame.config(cursor="")
            else:
                statusbar.config(text="Error: Directory does not exist: "+mode)
        except NameError:
            statusbar.config(text="Error: Directory is empty or invalid")
    else:
        statusbar.config(text="Error: Directory not selected")

def moveto(loc_mem2):
    global orig_file
    global new_path
    if en.get():
        try:
            '''
            try:
                if loc_mem2:
                    mvdir = filedialog.askdirectory(parent=frame, initialdir=loc_mem2, title='Please select a directory')
                else:
                    mvdir = filedialog.askdirectory(parent=frame, initialdir=path.moveto, title='Please select a directory')
            except:
                mvdir = filedialog.askdirectory(parent=frame, initialdir=os.getcwd(), title='Please select a directory')
            loc_mem2 = mvdir
            '''
            mvdir = filedialog.askdirectory(parent=frame, initialdir=loc_mem2, title='Please select a directory')
            if os.path.isdir(mvdir):
                try:
                    if os.path.isfile(playlist[current]):
                        frame.config(cursor="watch")
                        frame.update()
                        shutil.move(playlist[current], mvdir)
                        orig_file = playlist[current]
                        new_path = mvdir
                        statusbar.config(text="Moved: "+playlist[current]+" => "+mvdir)
                        logging.info(f"Moved: {playlist[current]} => {mvdir}")
                        frame.config(cursor="")
                        play(+1)
                    else:
                        statusbar.config(text="Error: Source file does not exist: "+(playlist[current]).split('/')[-1])
                except shutil.Error:
                    statusbar.config(text="Error: "+(playlist[current]).split('/')[-1]+": already exists at destination: "+mvdir)
                    frame.config(cursor="")
                except FileNotFoundError:
                    statusbar.config(text="Error: File not found: "+(playlist[current]).split('/')[-1])
                    frame.config(cursor="")
                except IndexError:
                    statusbar.config(text="Error: No file in Directory: " + en.get())
                    frame.config(cursor="")
            else:
                statusbar.config(text="Error: Directory does not exist: "+mvdir)
        except TypeError:
            statusbar.config(text="Info: Move Directory operation cancelled by User")
        except NameError:
            statusbar.config(text="Error: Directory is empty or invalid")
    else:
        statusbar.config(text="Error: Directory not selected")

def delete():
    if en.get():
        try:
            if os.path.isfile(playlist[current]):
                send2trash(playlist[current])
                statusbar.config(text="Deleted: "+playlist[current])
                logging.info(f"Deleted: {playlist[current]}")
                #
                play(+1)
            else:
                statusbar.config(text="Error: File not found/moved/already deleted:" + playlist[current])
        except NameError:
            statusbar.config(text="Error: Directory does not exist or not selected")
    else:
        statusbar.config(text="Error: Directory not selected")

def exit():
    for proc in psutil.process_iter():
        if proc.name() == "vlc":
            proc.kill()
    root.quit()

def vmode(delta):
    global curr
    if not (0 <= curr + delta < len(MODES)):
        statusbar.config(text="Info: End of Directory List")
        return
    curr += delta
    v.set(MODES[curr][1])

def restart():
    python = sys.executable
    os.execl(python, python, * sys.argv)

def undo():
    try:
        name = orig_file.split('/')[-1]
        path = os.path.join(new_path +'/'+name)
        orig_dir = os.path.dirname(orig_file)
        if os.path.isfile(path):
            if os.path.isdir(orig_dir):
                shutil.move(path,orig_dir)
                statusbar.config(text="Undo: Moved file: "+name+" to Dir "+orig_dir)
                logging.info(f"Undo: Moved file: '{name}' to Dir '{orig_dir}'")
            else:
                statusbar.config(text="Error: Source Dir does not exist: "+ orig_dir)
        else:
            statusbar.config(text="Error: File not found: "+ name + "in Dir: " + path)
    except NameError:
        statusbar.config(text="Error: No file moved, Cannot use Undo function")
        

# Keyboard Binding related functions
def playnext(event):
    play(+1)

def playprev(event):
    play(-1)

def playcurr(event):
    play(0)

def br(event):
    browse()

def delt(event):
    delete()

def modeup(event):
    vmode(-1)

def modedown(event):
    vmode(+1)

def on_shift_click(event,sel_path):
    if event.state & 0x0001:  # Shift key is pressed (bitmask check)
        moveto(sel_path)
    else:
        move(sel_path)

# Menu Configuration
menu = Menu(frame)

item1 = Menu(menu, tearoff=0)
item1.add_command(label='Open Dir', command=openfolder)
#item1.add_command(label='List Files', command=ls_dir)
item1.add_separator()
item1.add_command(label='Restart', command=restart)
item1.add_command(label='Exit', command=exit)

menu.add_cascade(label='File', menu=item1)

root.config(menu=menu)

# Buttons Config:
Button(frame1, text="Browse", command=browse).grid(row=0, column=0)
Button(frame1, text='Play (\u23CE)', command=lambda: play(0), width=7).grid(row=0, column=1)
Button(frame1, text='Prev (\u2190)', command=lambda: play(-1), width=7).grid(row=0, column=2)
Button(frame1, text='Next (\u2192)', command=lambda: play(+1), width=7).grid(row=0, column=3)
Button(frame1, text="Undo", command=undo).grid(row=0, column=4)
Button(frame1, text="Delete", command=lambda: delete(), width=10, fg="red").grid(row=0, column=5)

# Entry Box
en = Entry(frame1)
en.grid(row=1, column=0, columnspan=6, sticky=W, ipadx=150)

# Directory buttons
v = StringVar()

i = 0    # no of Row for the buttons in column no 4
j = 4    # no of Column (4 or 5)

with open('dirlist.ini') as my_file:
    array = my_file.readlines()
        
try:
    for array_line in array:
        array_info = array_line.strip()
        if array_info == 'NEXT':
            j = j+1
            i = 0
        else:
            text,mode = array_info.split(';')

            if j <= 8:
                if text == 'MOVETO':
                    b = Button(frame3, text=text, textvariable=mode, command=lambda mode=mode: moveto(mode), width=10)
                    b.grid(row=i, column=j, sticky=W)
                else:
                    #b = Button(frame3, text=text, textvariable=mode, command=lambda mode=mode: move(mode), width=10)
                    b = Button(frame3, text=text, textvariable=mode, width=10)
                    b.grid(row=i, column=j, sticky=W)
                    b.bind("<Button-1>", lambda ev, mode=mode: on_shift_click(ev, mode))
                
            else:
                if text == 'MOVETO':
                    b = Button(frame4, text=text, textvariable=mode, command=lambda mode=mode: moveto(mode), width=10)
                    b.grid(row=i, column=j, sticky=W)
                else:
                    #b = Button(frame4, text=text, textvariable=mode, command=lambda mode=mode: move(mode), width=10)
                    b = Button(frame4, text=text, textvariable=mode, width=10)
                    b.grid(row=i, column=j, sticky=W)
                    b.bind("<Button-1>", lambda ev, mode=mode: on_shift_click(ev, mode))

            # Validate Directories & disable button if not present
            if not os.path.exists(mode):
                statusbar.config(text="Dir not found: "+ text +" - "+ mode)
                b.config(state=DISABLED)
            i += 1
except ValueError:
    statusbar.config(text="Error: Data in Dirlist.ini not correctly formatted")
    
if i==0:
    statusbar.config(text="Error: No Directories found in Dirlist.ini")
    
statusbar.config(text="Ready..")

root.title("Pic Collection Manager")
root.bind('<Return>', playcurr)
root.bind('<Left>', playprev)
root.bind('<Right>', playnext)
#root.bind('z', mv)
root.bind('x', delt)
root.bind('b', br)

try:
    img = PhotoImage(file='icon.png')
    root.tk.call('wm', 'iconphoto', root._w, img)
except:
    statusbar.config(text="Error: icon.png file not found")

root.mainloop()

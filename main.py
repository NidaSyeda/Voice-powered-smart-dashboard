"""
🎙️ VOICE-POWERED SMART PERSONAL DASHBOARD
PIMV Mini Project - Experiment No. 11

✨ SIMPLE VERSION - Tasks show in analytics automatically
Uses: Tkinter, SpeechRecognition, pyttsx3, Matplotlib, Pillow
"""

import tkinter as tk
from tkinter import messagebox
import speech_recognition as sr
import pyttsx3
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
import datetime
import threading

class SimpleVoiceDashboard:
    def __init__(self, root):
        """Initialize the dashboard"""
        self.root = root
        self.root.title("Voice-Powered Smart Dashboard")
        self.root.geometry("1000x700")
        self.root.resizable(False, False)
        
        # Light theme colors
        self.colors = {
            'bg': '#f0f4f8',
            'primary': '#2196f3',
            'success': '#4caf50',
            'warning': '#ff9800',
            'danger': '#f44336',
            'card': '#ffffff',
            'text': '#212121',
            'text_light': '#757575',
            'accent': '#03a9f4'
        }
        
        # Voice engine setup (FAST)
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 3000
        self.recognizer.dynamic_energy_threshold = False
        self.recognizer.pause_threshold = 0.5
        
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 200)
        self.engine.setProperty('volume', 1.0)
        
        # Simple data: just track task count by category
        self.tasks = []
        self.task_counts = {}  # Automatically count tasks per category
        
        self.is_listening = False
        self.voice_enabled = True
        
        # Build GUI
        self.create_gui()
        
        # Welcome
        self.update_status("Ready! Add tasks to see analytics", "success")
        # SPEAK: Welcome message
        self.speak("Welcome to Voice Powered Dashboard. Add tasks using voice or text entry to see analytics")
        
    def create_gui(self):
        """Create simple, clean GUI"""
        
        # === BACKGROUND ===
        try:
            bg_img = Image.open("dashboard_bg.png")
            bg_img = bg_img.resize((1000, 700), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(bg_img)
            tk.Label(self.root, image=self.bg_photo).place(x=0, y=0, relwidth=1, relheight=1)
        except:
            self.root.configure(bg=self.colors['bg'])
        
        # === HEADER ===
        header = tk.Frame(self.root, bg=self.colors['primary'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="🎙️ VOICE-POWERED DASHBOARD",
            font=("Arial", 28, "bold"),
            bg=self.colors['primary'],
            fg='white'
        ).pack(expand=True)
        
        # === STATUS BAR ===
        status_container = tk.Frame(self.root, bg=self.colors['card'], height=70)
        status_container.pack(fill=tk.X, padx=30, pady=15)
        status_container.pack_propagate(False)
        
        self.status_icon = tk.Label(
            status_container,
            text="✅",
            font=("Arial", 32),
            bg=self.colors['card']
        )
        self.status_icon.pack(side=tk.LEFT, padx=15)
        
        self.status_text = tk.Label(
            status_container,
            text="Ready! Add tasks to see analytics",
            font=("Arial", 16, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text'],
            anchor='w'
        )
        self.status_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        # Time display
        self.time_label = tk.Label(
            status_container,
            text="",
            font=("Arial", 14),
            bg=self.colors['card'],
            fg=self.colors['text_light']
        )
        self.time_label.pack(side=tk.RIGHT, padx=15)
        self.update_time()
        
        # === MAIN CONTENT ===
        content = tk.Frame(self.root, bg=self.colors['bg'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 10))
        
        # LEFT: Tasks
        left_card = tk.Frame(content, bg=self.colors['card'], relief=tk.RAISED, bd=2)
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        tk.Label(
            left_card,
            text="📝 MY TASKS",
            font=("Arial", 18, "bold"),
            bg=self.colors['card'],
            fg=self.colors['primary']
        ).pack(pady=15)
        
        # Input frame
        input_frame = tk.Frame(left_card, bg=self.colors['card'])
        input_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        self.task_entry = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg='#f5f5f5',
            relief=tk.FLAT,
            fg=self.colors['text']
        )
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.task_entry.insert(0, "e.g., Study Math, Exercise, Read Book")
        self.task_entry.bind('<FocusIn>', lambda e: self.clear_placeholder())
        self.task_entry.bind('<Return>', lambda e: self.add_task_manual())
        
        tk.Button(
            input_frame,
            text="➕",
            font=("Arial", 14, "bold"),
            bg=self.colors['success'],
            fg='white',
            relief=tk.FLAT,
            cursor="hand2",
            command=self.add_task_manual,
            width=3,
            pady=7
        ).pack(side=tk.RIGHT)
        
        # Task list
        list_frame = tk.Frame(left_card, bg=self.colors['card'])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        self.task_listbox = tk.Listbox(
            list_frame,
            font=("Arial", 12),
            bg='#fafafa',
            fg=self.colors['text'],
            selectbackground=self.colors['primary'],
            selectforeground='white',
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=0
        )
        self.task_listbox.pack(fill=tk.BOTH, expand=True)
        # SPEAK: Read selected task when clicked
        self.task_listbox.bind('<<ListboxSelect>>', self.read_selected_task)
        
        # Clear button
        tk.Button(
            left_card,
            text="🗑️ Clear All",
            font=("Arial", 10),
            bg=self.colors['danger'],
            fg='white',
            relief=tk.FLAT,
            cursor="hand2",
            command=self.clear_all,
            pady=8
        ).pack(fill=tk.X, padx=15, pady=(0, 5))
        
        # Read all tasks button
        tk.Button(
            left_card,
            text="🔊 Read All Tasks",
            font=("Arial", 10),
            bg=self.colors['accent'],
            fg='white',
            relief=tk.FLAT,
            cursor="hand2",
            command=self.read_all_tasks,
            pady=8
        ).pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # RIGHT: Analytics Chart
        right_card = tk.Frame(content, bg=self.colors['card'], relief=tk.RAISED, bd=2)
        right_card.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(
            right_card,
            text="📊 TASK ANALYTICS",
            font=("Arial", 18, "bold"),
            bg=self.colors['card'],
            fg=self.colors['primary']
        ).pack(pady=15)
        
        # Chart frame
        self.chart_frame = tk.Frame(right_card, bg=self.colors['card'])
        self.chart_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        self.update_chart()
        
        # === BOTTOM CONTROLS ===
        control = tk.Frame(self.root, bg=self.colors['bg'], height=90)
        control.pack(side=tk.BOTTOM, fill=tk.X, padx=30, pady=(5, 15))
        control.pack_propagate(False)
        
        # Big mic button
        self.mic_button = tk.Button(
            control,
            text="🎤\nSPEAK",
            font=("Arial", 16, "bold"),
            bg=self.colors['primary'],
            fg='white',
            activebackground='#1976d2',
            relief=tk.RAISED,
            cursor="hand2",
            command=self.start_listening,
            width=6,
            height=2,
            bd=3
        )
        self.mic_button.pack(side=tk.LEFT, padx=(0, 15))
        
        # Other buttons
        btn_frame = tk.Frame(control, bg=self.colors['bg'])
        btn_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        buttons = [
            ("🕐 Time", self.show_time, self.colors['warning']),
            ("🔊 Voice", self.toggle_voice, self.colors['success']),
            ("❌ Exit", self.exit_app, self.colors['danger'])
        ]
        
        for text, cmd, color in buttons:
            tk.Button(
                btn_frame,
                text=text,
                font=("Arial", 12, "bold"),
                bg=color,
                fg='white',
                activebackground=color,
                relief=tk.FLAT,
                cursor="hand2",
                command=cmd,
                pady=15
            ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Hint
        tk.Label(
            self.root,
            text="💡 Say: 'add task [name]' | 'read tasks' | 'time' | 'exit'  •  Click anywhere for voice feedback",
            font=("Arial", 10),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side=tk.BOTTOM, pady=(0, 10))
    
    def clear_placeholder(self):
        """Clear placeholder text"""
        if "e.g." in self.task_entry.get():
            self.task_entry.delete(0, tk.END)
            # SPEAK: Prompt user
            self.speak("Text field is ready. Type your task name")
    
    def update_chart(self):
        """Update analytics chart based on tasks"""
        # Clear old chart
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        
        # If no tasks, show message
        if not self.task_counts:
            tk.Label(
                self.chart_frame,
                text="📊\n\nNo tasks yet!\n\nAdd tasks to see\nyour analytics here",
                font=("Arial", 13),
                bg=self.colors['card'],
                fg=self.colors['text_light'],
                justify=tk.CENTER
            ).pack(expand=True)
            return
        
        # SPEAK: Chart update announcement
        total_tasks = sum(self.task_counts.values())
        categories_count = len(self.task_counts)
        self.speak(f"Analytics updated. {total_tasks} total tasks in {categories_count} categories")
        
        # Create chart - SMALLER SIZE TO FIT
        fig, ax = plt.subplots(figsize=(4.5, 3), facecolor='white', dpi=80)
        
        categories = list(self.task_counts.keys())
        values = list(self.task_counts.values())
        colors = ['#2196f3', '#4caf50', '#ff9800', '#f44336', '#9c27b0', 
                 '#00bcd4', '#795548', '#607d8b', '#e91e63', '#3f51b5']
        
        bars = ax.bar(categories, values, color=colors[:len(categories)], 
                     edgecolor='#333', linewidth=1.5, width=0.6)
        
        ax.set_ylabel('Count', fontsize=10, fontweight='bold')
        ax.set_ylim(0, max(values) + 1)
        ax.set_facecolor('#fafafa')
        
        # Add count labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{int(height)}', ha='center', va='bottom',
                   fontweight='bold', fontsize=9)
        
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(labelsize=9)
        
        plt.xticks(rotation=15, ha='right', fontsize=9)
        plt.tight_layout(pad=0.5)
        
        # Embed
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def update_time(self):
        """Update time"""
        self.time_label.config(text=datetime.datetime.now().strftime("%I:%M:%S %p"))
        self.root.after(1000, self.update_time)
    
    def update_status(self, msg, type="info"):
        """Update status bar"""
        icons = {"success": "✅", "listening": "🎧", "processing": "⚙️", 
                "error": "❌", "info": "💬"}
        self.status_icon.config(text=icons.get(type, "💬"))
        self.status_text.config(text=msg)
        self.root.update()
        
        # SPEAK: Announce status changes (except for routine updates)
        if type in ["error", "success", "info"] and self.voice_enabled:
            # Don't speak "Ready" status repeatedly
            if "Ready" not in msg and "Command:" not in msg:
                # Clean the message for speech (remove emojis)
                clean_msg = msg.replace("✅", "").replace("❌", "").replace("⏱️", "").replace("❓", "").replace("🗑️", "").replace("🕐", "").replace("🔊", "").strip()
                if clean_msg:
                    threading.Thread(target=lambda: [self.engine.say(clean_msg), self.engine.runAndWait()], daemon=True).start()
    
    def speak(self, text):
        """Text to speech"""
        if self.voice_enabled:
            threading.Thread(target=lambda: [self.engine.say(text), 
                           self.engine.runAndWait()], daemon=True).start()
    
    def start_listening(self):
        """Start voice recognition"""
        if self.is_listening:
            return
        
        self.is_listening = True
        self.mic_button.config(bg=self.colors['danger'], text="🎧\nLISTEN")
        self.update_status("🎧 Listening... Speak now!", "listening")
        # SPEAK: Prompt user
        self.speak("I'm listening. Please speak your command")
        threading.Thread(target=self.listen_voice, daemon=True).start()
    
    def listen_voice(self):
        """Listen and process voice"""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.1)
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=5)
                
                self.root.after(0, lambda: self.update_status("⚙️ Processing...", "processing"))
                command = self.recognizer.recognize_google(audio).lower()
                self.root.after(0, lambda: self.execute_command(command))
                
        except sr.WaitTimeoutError:
            self.root.after(0, lambda: self.update_status("⏱️ No speech", "error"))
            # SPEAK: Timeout message
            self.speak("I didn't hear anything. Please try again")
        except sr.UnknownValueError:
            self.root.after(0, lambda: self.update_status("❓ Didn't understand", "error"))
            # SPEAK: Couldn't understand
            self.speak("Sorry, I couldn't understand that. Please speak clearly and try again")
        except:
            self.root.after(0, lambda: self.update_status("❌ Mic error", "error"))
            # SPEAK: Error message
            self.speak("Microphone error. Please check your microphone and try again")
        finally:
            self.is_listening = False
            self.root.after(0, lambda: self.mic_button.config(bg=self.colors['primary'], text="🎤\nSPEAK"))
            self.root.after(2000, lambda: self.update_status("Ready! Add tasks to see analytics", "success"))
            # SPEAK: Ready for next command
            self.root.after(2500, lambda: self.speak("Ready for next command"))
    
    def execute_command(self, cmd):
        """Execute voice command"""
        self.update_status(f"Command: '{cmd}'", "info")
        # SPEAK: Confirm command received
        
        if "add task" in cmd:
            task = cmd.replace("add task", "").strip()
            if task:
                self.add_task(task)
            else:
                self.speak("Please say the task name after saying add task")
        elif "read" in cmd or "list" in cmd:
            self.read_all_tasks()
        elif "time" in cmd:
            self.show_time()
        elif "exit" in cmd or "quit" in cmd:
            self.exit_app()
        elif "clear" in cmd:
            self.clear_all()
        else:
            self.update_status(f"❓ Unknown: '{cmd}'", "error")
            # SPEAK: Unknown command with suggestion
            self.speak(f"Sorry, I don't understand the command {cmd}. Try saying add task, read tasks, time, or exit")
    
    def add_task(self, task_name):
        """Add task and update analytics"""
        # Extract category (first word)
        category = task_name.split()[0].title()
        
        # Add to task list
        self.tasks.append(task_name)
        self.task_listbox.insert(tk.END, f"  ✓ {task_name.title()}")
        
        # Update count for analytics
        if category in self.task_counts:
            self.task_counts[category] += 1
        else:
            self.task_counts[category] = 1
        
        # Refresh chart
        self.update_chart()
        
        self.update_status(f"✅ Added: {task_name}", "success")
        
        # SPEAK: Tell user what was added
        self.speak(f"Added {task_name}. Total {category} tasks: {self.task_counts[category]}")
    
    def add_task_manual(self):
        """Add task from text entry"""
        task = self.task_entry.get().strip()
        if task and "e.g." not in task:
            self.add_task(task)
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, "e.g., Study Math, Exercise, Read Book")
        else:
            # SPEAK: Prompt for task name
            self.speak("Please enter a task name first")
            self.task_entry.focus()
    
    def read_selected_task(self, event):
        """Read out the selected task"""
        try:
            selection = self.task_listbox.curselection()
            if selection:
                index = selection[0]
                task = self.task_listbox.get(index).replace("✓", "").strip()
                # SPEAK: Read the selected task
                self.speak(f"Selected task: {task}")
        except:
            pass
    
    def read_all_tasks(self):
        """Read all tasks aloud"""
        if not self.tasks:
            self.speak("No tasks in the list")
            return
        
        # SPEAK: Announce all tasks
        count = len(self.tasks)
        if count == 1:
            self.speak(f"You have 1 task: {self.tasks[0]}")
        else:
            task_list = ", ".join(self.tasks)
            self.speak(f"You have {count} tasks: {task_list}")
        
        # Also read analytics summary
        if self.task_counts:
            summary = ". ".join([f"{cat} has {count} tasks" for cat, count in self.task_counts.items()])
            self.speak(f"Analytics summary: {summary}")
    
    def clear_all(self):
        """Clear everything"""
        if self.tasks:
            count = len(self.tasks)
            self.tasks.clear()
            self.task_counts.clear()
            self.task_listbox.delete(0, tk.END)
            self.update_chart()
            self.update_status("🗑️ Cleared all", "success")
            # SPEAK: Tell how many items cleared
            self.speak(f"Cleared {count} tasks. Dashboard is now empty")
        else:
            self.update_status("ℹ️ No tasks to clear", "info")
            # SPEAK: Nothing to clear
            self.speak("No tasks to clear. Dashboard is already empty")
    
    def show_time(self):
        """Show time"""
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p")
        date_str = now.strftime("%A, %B %d")
        self.update_status(f"🕐 {time_str} • {date_str}", "info")
        # SPEAK: Full time and date
        self.speak(f"The time is {time_str} on {date_str}")
    
    def toggle_voice(self):
        """Toggle voice"""
        self.voice_enabled = not self.voice_enabled
        status = "enabled" if self.voice_enabled else "disabled"
        self.update_status(f"🔊 Voice {status.upper()}", "info")
        # SPEAK: Only if enabling (otherwise can't hear it!)
        if self.voice_enabled:
            self.speak(f"Voice output is now {status}. I will speak for all actions")
        else:
            # Show message since voice is off
            messagebox.showinfo("Voice Off", "Voice output disabled. Click again to enable.")
    
    def exit_app(self):
        """Exit"""
        self.update_status("👋 Goodbye!", "info")
        # SPEAK: Goodbye message
        self.speak("Goodbye! Thank you for using Voice Dashboard. Have a great day!")
        self.root.after(2500, self.root.destroy)  # Wait longer for speech

def main():
    root = tk.Tk()
    app = SimpleVoiceDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()
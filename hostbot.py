import pywinautoimport timeimport base64import discordfrom discord.ext import commandsimport asyncioimport tkinter as tkfrom tkinter import messagebox
Configure pywinauto
pywinauto.Application.backend = "uia"
Store encoded Zoom names
stored_zoom_names = {}
Global variables for configuration
DISCORD_BOT_TOKEN = NoneDISCORD_CHANNEL_ID = NoneZOOM_MEETING_ID = None
Tkinter GUI for setup
class SetupApp:    def init(self, root):        self.root = root        self.root.title("PUPHOSTbot Setup")        self.root.geometry("400x300")
    # GUI elements
    self.label_token = tk.Label(root, text="Discord Bot Token:")
    self.label_token.pack(pady=5)
    self.token_entry = tk.Entry(root, width=40, show="*")
    self.token_entry.pack(pady=5)
    
    self.label_channel = tk.Label(root, text="Discord Channel ID:")
    self.label_channel.pack(pady=5)
    self.channel_entry = tk.Entry(root, width=40)
    self.channel_entry.pack(pady=5)
    
    self.label_meeting = tk.Label(root, text="Zoom Meeting ID:")
    self.label_meeting.pack(pady=5)
    self.meeting_entry = tk.Entry(root, width=40)
    self.meeting_entry.pack(pady=5)
    
    self.submit_button = tk.Button(root, text="Start Bot", command=self.submit)
    self.submit_button.pack(pady=20)
    
def submit(self):
    global DISCORD_BOT_TOKEN, DISCORD_CHANNEL_ID, ZOOM_MEETING_ID
    DISCORD_BOT_TOKEN = self.token_entry.get()
    DISCORD_CHANNEL_ID = self.token_entry.get()
    ZOOM_MEETING_ID = self.meeting_entry.get()
    
    if not DISCORD_BOT_TOKEN or not DISCORD_CHANNEL_ID or not ZOOM_MEETING_ID:
        messagebox.showerror("Error", "All fields are required")
        return
    
    try:
        DISCORD_CHANNEL_ID = int(DISCORD_CHANNEL_ID)
        # Validate Zoom Meeting ID format (basic check for digits and hyphens)
        if not all(c.isdigit() or c == '-' for c in ZOOM_MEETING_ID):
            raise ValueError("Invalid Zoom Meeting ID")
        # Close setup window and start bot
        self.root.destroy()
        asyncio.run(start_bot())
    except ValueError:
        messagebox.showerror("Error", "Invalid Channel ID or Zoom Meeting ID")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start bot: {e}")

Zoom automation function
def assign_cohost(encoded_name):    try:        # Decode base64 name        decoded_name = base64.b64decode(encoded_name).decode('utf-8')
    # Connect to Zoom application
    app = pywinauto.Application().connect(title_re="Zoom Meeting.*")
    zoom_window = app.window(title_re="Zoom Meeting.*")
    
    # Make sure Zoom window is focused
    zoom_window.set_focus()
    
    # Open participant panel
    zoom_window.type_keys("%f2")  # Alt+F2
    time.sleep(1)
    
    # Find search edit control
    search_edit = zoom_window.child_window(title="Input search keyword Find a participant", control_type="Edit")
    search_edit.wait('exists', timeout=5, retry_interval=0.5)
    if not search_edit.exists():
        raise Exception("Search edit not found")
    
    # Set text
    search_edit.set_text(decoded_name)
    search_edit.type_keys("{ENTER}")
    time.sleep(1)
    
    # Navigate to More button (assuming 3 Tabs)
    zoom_window.type_keys("{TAB}{TAB}{TAB}{ENTER}")
    time.sleep(0.5)
    
    # Type "Make co-host" and press Enter
    zoom_window.type_keys("Make co-host{ENTER}")
    time.sleep(0.5)
    
    # Confirm
    zoom_window.type_keys("{TAB}{ENTER}")
    return True
except Exception as e:
    print(f"Error: {e}")
    return False

Discord bot view for control widget
class HostBotView(discord.ui.View):    def init(self):        super().init(timeout=None)
@discord.ui.button(label="Update Zoom Name", emoji="📋", style=discord.ButtonStyle.primary)
async def update_zoom_name(self, interaction: discord.Interaction, button: discord.ui.Button):
    modal = ZoomNameModal()
    await interaction.response.send_modal(modal)

@discord.ui.button(label="Assign CoHost", emoji="🔒", style=discord.ButtonStyle.secondary)
async def assign_cohost(self, interaction: discord.Interaction, button: discord.ui.Button):
    try:
        if interaction.user.id in stored_zoom_names:
            encoded_name = stored_zoom_names[interaction.user.id]
            result = assign_cohost(encoded_name)
            if result:
                await interaction.response.send_message(
                    f"Co-Host assigned successfully for encoded name: {encoded_name}",
                    ephemeral=True
                )
            else:
                await interaction.response.send_message(
                    "Failed to assign Co-Host. Ensure Zoom is open and the meeting is active.",
                    ephemeral=True
                )
        else:
            await interaction.response.send_message(
                "Please update your Zoom name first using 📋 Update Zoom Name",
                ephemeral=True
            )
    except Exception as e:
        await interaction.response.send_message(
            f"Error assigning Co-Host: {e}",
            ephemeral=True
        )

@discord.ui.button(label="Admin Tools", emoji="⚙️", style=discord.ButtonStyle.danger)
async def admin_tools(self, interaction: discord.Interaction, button: discord.ui.Button):
    admin_roles = ["Server Admin", "Management"]
    user_roles = [role.name for role in interaction.user.roles]
    
    if any(role in admin_roles for role in user_roles):
        view = AdminToolsView()
        await interaction.response.send_message("Admin Tools Panel", view=view, ephemeral=True)
    else:
        await interaction.response.send_message(
            "You don't have the required roles (Server Admin or Management) to access Admin Tools",
            ephemeral=True
        )

Admin tools view
class AdminToolsView(discord.ui.View):    def init(self):        super().init(timeout=None)
@discord.ui.button(label="Unmute", emoji="🎙️", style=discord.ButtonStyle.green)
async def unmute(self, interaction: discord.Interaction, button: discord.ui.Button):
    await interaction.response.send_message("Unmute action triggered", ephemeral=True)

@discord.ui.button(label="Next Video", emoji="🎥", style=discord.ButtonStyle.green)
async def next_video(self, interaction: discord.Interaction, button: discord.ui.Button):
    await interaction.response.send_message("Next Video action triggered", ephemeral=True)

@discord.ui.button(label="Super Admin: Claim Host", emoji="🏳️‍🌈", style=discord.ButtonStyle.red)
async def claim_host(self, interaction: discord.Interaction, button: discord.ui.Button):
    if interaction.user.id in stored_zoom_names:
        encoded_name = stored_zoom_names[interaction.user.id]
        await interaction.response.send_message(
            f"Super Admin: Host claimed with encoded name {encoded_name}",
            ephemeral=True
        )
    else:
        await interaction.response.send_message(
            "No Zoom name set. Please use 📋 Update Zoom Name first",
            ephemeral=True
        )

Modal for updating Zoom name
class ZoomNameModal(discord.ui.Modal, title="Update Zoom Name"):    zoom_name = discord.ui.TextInput(        label="Enter Zoom Name",        placeholder="Your Zoom display name",        required=True    )
async def on_submit(self, interaction: discord.Interaction):
    try:
        encoded_name = base64.b64encode(self.zoom_name.value.encode()).decode()
        stored_zoom_names[interaction.user.id] = encoded_name
        await interaction.response.send_message(
            f"Zoom name updated and encoded: {encoded_name}",
            ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(
            f"Error updating Zoom name: {e}",
            ephemeral=True
        )

Discord bot
async def start_bot():    intents = discord.Intents.default()    intents.message_content = True    bot = commands.Bot(command_prefix='/', intents=intents)
@bot.event
async def on_ready():
    print(f"Bot logged in as {bot.user}")
    channel = bot.get_channel(DISCORD_CHANNEL_ID)
    if channel:
        await channel.send(f"PUPHOSTbot is online! Use /SetupHostbot to display the control widget or send a base64-encoded name to assign a co-host for Zoom meeting {ZOOM_MEETING_ID}.")
    else:
        print(f"Error: Channel ID {DISCORD_CHANNEL_ID} not found")

@bot.command()
async def SetupHostbot(ctx):
    embed = discord.Embed(
        title="HostBot Control Widget",
        description="Step 1: Use the buttons below to control the HostBot",
        color=discord.Color.blue()
    )
    view = HostBotView()
    await ctx.send(embed=embed, view=view)

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    if message.channel.id == DISCORD_CHANNEL_ID:
        try:
            # Assume message content is a base64-encoded name
            encoded_name = message.content.strip()
            base64.b64decode(encoded_name).decode('utf-8')
            result = assign_cohost(encoded_name)
            if result:
                await message.channel.send(f"Co-Host assigned successfully for encoded name: {encoded_name}")
            else:
                await message.channel.send("Failed to assign Co-Host. Ensure Zoom is open and the meeting is active.")
        except base64.binascii.Error:
            await message.channel.send("Invalid base64 encoded string")
        except UnicodeDecodeError:
            await message.channel.send("Decoded string is not valid UTF-8")
    await bot.process_commands(message)

try:
    await bot.start(DISCORD_BOT_TOKEN)
except Exception as e:
    print(f"Failed to start bot: {e}")

Run the GUI
if name == "main":    root = tk.Tk()    app = SetupApp(root)    root.mainloop()

# Smart School System

This is a Django-based Smart School Management System designed to automate student attendance tracking using Hikvision Face Recognition terminals. The system integrates with a Telegram bot to send real-time notifications to parents when their child arrives at or leaves the school.

![Dashboard](screenshots/dashboard.png)

## Features

*   **Student Management:** Manage student records, including photos for face recognition.
*   **Classroom & Parent Management:** Organize students by classrooms and link them to parents.
*   **Hikvision Integration:**
    *   Sync student data and face photos to Hikvision terminals directly from the admin panel.
    *   Fetch attendance logs (entry/exit times) from terminals.
    *   Supports automatic background synchronization.
*   **Attendance Tracking:**
    *   Records daily attendance (Arrival and Departure times).
    *   Handles logic for "First In" and "Last Out" timestamps.
*   **Telegram Notifications:**
    *   Parents can link their Telegram account using a unique 6-digit connection code.
    *   Receive instant notifications when the student passes through the terminal.
*   **Dashboard:** Visual interface for managing students, classrooms, terminals, and viewing attendance.

## Screenshots

### Student Profile
![Student Profile](screenshots/student_profile.png)

### Attendance History
![Attendance](screenshots/attendance.png)

### Terminals Management
![Terminals](screenshots/terminals.png)

## Prerequisites

*   Python 3.8+
*   Hikvision Face Recognition Terminal (supports ISAPI)
*   Telegram Bot Token

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Apply database migrations:**
    ```bash
    python config/manage.py migrate
    ```

4.  **Create a superuser:**
    ```bash
    python config/manage.py createsuperuser
    ```

5.  **Run the development server:**
    ```bash
    python config/manage.py runserver
    ```

## Configuration

### 1. Telegram Bot Setup
To enable Telegram notifications, you need to update the bot token in the following files:

*   `config/core/management/commands/run_bot.py`: Update the `BOT_TOKEN` variable.
*   `config/utils/telegram_utils.py`: Update the `BOT_TOKEN` variable.

### 2. Hikvision Terminal Setup
1.  Log in to the Admin Panel (`/admin`) or the Dashboard.
2.  Go to the **Terminals** (Device) section.
3.  Add a new Terminal with the following details:
    *   **Name:** E.g., "Main Entrance"
    *   **IP Address:** The local IP of the device (e.g., `192.168.1.64`)
    *   **Port:** Usually `80`
    *   **Username/Password:** Credentials for the Hikvision device.

## Usage

### Running the Telegram Bot
To start the Telegram bot listener (for parents to register):
```bash
python config/manage.py run_bot
```

### Syncing Logs Manually
To force a sync of today's attendance logs:
```bash
python config/manage.py sync_logs
```

### Automatic Synchronization
The system uses `APScheduler` to automatically sync logs every 2 minutes when the Django server is running (`runserver`). This is configured in `config/core/updater.py`.

### Adding Students & Syncing to Device
1.  Add a student in the Admin panel or Dashboard.
2.  Upload a face photo (JPG format recommended).
3.  In the Admin panel (`/admin/core/student/`), select the student(s) and choose the **"Tanlanganlarni Terminalga yuklash"** (Push to Terminal) action. This will upload the user ID and Face Data to the Hikvision device.

## Project Structure

*   **config/**: Main project configuration.
*   **core/**: Core models (Student, Parent, School, Classroom) and bot logic.
*   **attendance/**: Attendance models and logic.
*   **device/**: Terminal configuration models.
*   **utils/**: Helper scripts for Hikvision ISAPI (`hikvision_lib.py`) and Telegram (`telegram_utils.py`).
*   **templates/**: HTML templates for the dashboard.

## License
[MIT](https://choosealicense.com/licenses/mit/)

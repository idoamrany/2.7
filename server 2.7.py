import socket
import glob
import os
import shutil
import subprocess
from idlelib.editor import darwin

import pyautogui
import logging
from protocol_2_7 import send_message, recv_message

# --- Logging setup ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

HOST = "0.0.0.0"
PORT = 5000
QUEUE_LEN = 1

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(QUEUE_LEN)

ALLOWED_PROGRAMS = {"notepad.exe", "calc.exe", "mspaint.exe"}

logging.info("Server running... waiting for connection")

client_socket, address = server_socket.accept()
logging.info(f"Client connected: {address}")


def dir_command(path):
    #this function tels you all the fails in the fail
    logging.info(f"dir_command called with path: {path}")
    try:
        files = glob.glob(path + "\\*.*")
        result = "\n".join(files) if files else "No files found"
        logging.info(f"dir_command result: {result}")
        return result
    except Exception as e:
        logging.error(f"dir_command error: {e}")
        return f"Error: {e}"


def delete(path):
    #this function deletes the fail that you give it
    logging.info(f"delete called with path: {path}")
    try:
        if os.path.isfile(path):
            os.remove(path)
            logging.info("File deleted successfully")
            return "File deleted"
        else:
            logging.warning("File not found")
            return "File not found"
    except Exception as e:
        logging.error(f"delete error: {e}")
        return f"Error: {e}"


def copy(src, dst):
    #this function copy the fail to another fail
    logging.info(f"copy called from {src} to {dst}")
    try:
        if os.path.isfile(src):
            shutil.copy(src, dst)
            logging.info("File copied successfully")
            return "File copied"
        else:
            logging.warning("Source file not found")
            return "Source file not found"
    except Exception as e:
        logging.error(f"copy error: {e}")
        return f"Error: {e}"


def execute(path):
    #this function runs the program that you give it
    logging.info(f"execute called with path: {path}")
    try:
        prog = os.path.basename(path)
        if prog not in ALLOWED_PROGRAMS:
            logging.warning(f"Program '{prog}' not allowed")
            return f"Program '{prog}' not allowed"
        subprocess.call(path)
        logging.info(f"Executed {prog}")
        return f"Executed {prog}"
    except Exception as e:
        logging.error(f"execute error: {e}")
        return f"Error: {e}"


def take_screenshot():
    #this function takes a screenshot and save it
    logging.info("take_screenshot called")
    try:
        img = pyautogui.screenshot()
        img.save("screen.jpg")
        logging.info("Screenshot saved as screen.jpg")
        return "Screenshot saved as screen.jpg"
    except Exception as e:
        logging.error(f"take_screenshot error: {e}")
        return f"Error: {e}"


def send_screenshot():
    #this function sends the screenshot to the client
    logging.info("send_screenshot called")
    try:
        with open("screen.jpg", "rb") as f:
            data = f.read()
            logging.info(f"Screenshot data size: {len(data)} bytes")
            return data
    except Exception as e:
        logging.error(f"send_screenshot error: {e}")
        return b""


def main():
    logging.info("main loop started")
    while True:
        try:
            cmd_bytes, data_bytes = recv_message(client_socket)
            logging.info(f"Received command bytes: {cmd_bytes}, data bytes length: {len(data_bytes)}")

            cmd = cmd_bytes.decode()
            args = data_bytes.decode().split()
            logging.info(f"Decoded command: {cmd}, args: {args}")

            if cmd == "dir":
                reply = dir_command(args[0])
                send_message(client_socket, b"reply", reply.encode())

            elif cmd == "delete":
                reply = delete(args[0])
                send_message(client_socket, b"reply", reply.encode())

            elif cmd == "copy":
                reply = copy(args[0], args[1])
                send_message(client_socket, b"reply", reply.encode())

            elif cmd == "execute":
                reply = execute(args[0])
                send_message(client_socket, b"reply", reply.encode())

            elif cmd == "take_screenshot":
                reply = take_screenshot()
                send_message(client_socket, b"reply", reply.encode())

            elif cmd == "send_screenshot":
                img_data = send_screenshot()
                send_message(client_socket, b"image", img_data)

            elif cmd == "exit":
                logging.info("Client disconnected")
                client_socket.close()
                break

            else:
                logging.warning(f"Invalid command received: {cmd}")
                send_message(client_socket, b"reply", b"Invalid command")

        except Exception as e:
            logging.error(f"Error in main loop: {e}")
            break


if __name__ == '__main__':

    test_dir_output = dir_command(os.getcwd())
    assert isinstance(test_dir_output, str)

    test_delete = delete("this_file_should_not_exist_123.txt")
    assert isinstance(test_delete, str)

    test_copy = copy("fake_source.txt", "fake_dest.txt")
    assert isinstance(test_copy, str)

    test_exec = execute("not_allowed_program.exe")
    assert "not allowed" in test_exec.lower()

    test_ss = send_screenshot()
    assert isinstance(test_ss, (bytes, bytearray))
    main()

import socket
from protocol_2_7 import send_message, recv_message

HOST = "127.0.0.1"
PORT = 5000

VALID_COMMANDS = [
    "dir",
    "delete",
    "copy",
    "execute",
    "take_screenshot",
    "send_screenshot",
    "exit"
]


def main():
    MAX_PACKET = 1024
    my_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        my_socket.connect((HOST, PORT))
        print("Connected to server.\n")

        while True:
            # Ask for the whole line (including arguments)
            user_input = input(
                "enter your request (use dir, delete, copy, execute, take_screenshot, send_screenshot or exit)\n"
            )

            # Extract command (first word)
            parts = user_input.split()
            if len(parts) == 0:
                print("You must enter something.")
                continue

            command = parts[0]

            # Check if valid
            if command not in VALID_COMMANDS:
                print("Invalid command. Try again.\n")
                continue

            # Prepare arguments
            args = " ".join(parts[1:])

            # Send through your protocol
            send_message(my_socket, command.encode(), args.encode())

            if command == "exit":
                print("Exiting client.")
                break

            # Receive reply
            reply_cmd, reply_data = recv_message(my_socket)

            if reply_cmd == b"reply":
                print("SERVER:", reply_data.decode())

            elif reply_cmd == b"image":
                # Save screenshot sent from server
                with open("received_screenshot.jpg", "wb") as img:
                    img.write(reply_data)
                print("SERVER: Screenshot saved as received_screenshot.jpg")

    except socket.error as error:
        print("Received error:", error)

    finally:
        my_socket.close()




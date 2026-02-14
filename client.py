#client.py
import socket
import os

HOST = "localhost"
PORT = 9999

def clear():
    os.system("clear")

def send_command(cmd):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        s.sendall(cmd.encode())
        data = s.recv(4096).decode()
        print(data)
        input("\nPress Enter to continue...")

def menu():
    while True:
        clear()
        print("""
==== CUSTOMER DATABASE ====
1. Find customer
2. Add customer
3. Delete customer
4. Update age
5. Update address
6. Update phone
7. Print report
8. Exit
""")
        choice = input("Select: ").strip()

        if choice == "1":
            name = input("Enter name: ")
            send_command(f"FIND|{name}")

        elif choice == "2":
            name = input("Name: ")
            age = input("Age: ")
            addr = input("Address: ")
            phone = input("Phone (###-#### or blank): ")
            send_command(f"ADD|{name}|{age}|{addr}|{phone}")

        elif choice == "3":
            name = input("Enter name: ")
            send_command(f"DELETE|{name}")

        elif choice == "4":
            name = input("Enter name: ")
            new_age = input("New age: ")
            send_command(f"UPDATE_AGE|{name}|{new_age}")

        elif choice == "5":
            name = input("Enter name: ")
            new_addr = input("New address: ")
            send_command(f"UPDATE_ADDR|{name}|{new_addr}")

        elif choice == "6":
            name = input("Enter name: ")
            new_phone = input("New phone (###-#### or blank): ")
            send_command(f"UPDATE_PHONE|{name}|{new_phone}")

        elif choice == "7":
            send_command("REPORT")

        elif choice == "8":
            print("Good bye!")
            break

        else:
            input("Invalid selection. Press Enter to continue...")

if __name__ == "__main__":
    menu()

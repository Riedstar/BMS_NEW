from db_connection import get_connection

def main():
    conn = get_connection()
    if conn:
        print("Connection test successful!")
        conn.close()
    else:
        print("Connection test failed.")

if __name__ == "__main__":
    main()

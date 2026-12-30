import socket



def web_page():
    html = """
    <html>
    <head>
    </head>
    <body>
        <h1>upload image</h1>
        <form name="upload_image" method="post" action="" enctype="multipart/form-data">
            <input type="file" name="img1" id="img1">
            <input type="submit">
        </form>
    </body>
</html>
    """
    return html.encode('utf-8')


# for processing the uploaded image data
def process_image(b):
    with open('test.jpg', 'wb') as img:
        img.write(b)
    print("image recieved into test.jpg")



# listen for socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # temp??
s.bind(('', 5000))
print("Started")

s.listen(1)


# keeps accepting new connections
while True:
    conn, addr = s.accept()
    print('Got a connection from %s' % str(addr))

    try:
        message = conn.recv(1024) # recieves a request
        print(message.split())
        
        # handle if get request
        if message.split()[0] == b'GET':
            response = web_page()
            conn.send(b'HTTP/1.1 200 OK\r\n')
            conn.send(b'Content-Type: text/html\r\n')
            conn.send(b'Connection: close\r\n')
            conn.send(b'\r\n')
            conn.sendall(response)
            conn.close()
        elif message.split()[0] == b'POST':
            buffer = ''
            print("POST RECIEVED")
            content_length_index = message.split().index(b'Content-Length:') + 1
            content_length = int(message.split()[content_length_index])
            print("Content length: %s" % content_length)


            # get data
            data_start_index = message.split().index(b'Content-Type:') + 2
            data = message.split()[data_start_index:]
            raw_img = b''.join(data)
            try:
                process_image(raw_img)
            except Exception as e:
                print(e)


            conn.send(b'HTTP/1.1 200 OK\r\n')
            conn.send(b'Content-Type: text/html\r\n')
            conn.send(b'Connection: close\r\n')
            conn.send(b'\r\n')
            conn.sendall(response)
            conn.close()


    except IOError:
        conn.send('404 Not Found')
        conn.close()

s.close()
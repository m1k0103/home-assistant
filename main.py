import socket
import os


class Server:
    def __init__(self):
        self.ip = '0.0.0.0'
        self.port = '80'

        self.s = socket.socket()
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        self.data_recv_size = 1024

        self.mime_types = {
            "png" : "image/png",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "gif": "image/gif",
            "webp":"image/webp"
        }

        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


    # gets the homepage from a html file
    def get_home_page(self):
        with open('index.html', 'rb') as f:
            contents = f.read()
        return bytes(contents)


    # get headers from client
    def get_headers(self, conn):
        data = b''
        while not data.endswith(b"\r\n\r\n"):
            data += conn.recv(1)
        return data


    # get data from client
    def get_body(self, conn, size):
        total_read = 0
        data = b''
        while total_read < size:
            data_to_append = conn.recv(self.data_recv_size)
            data += data_to_append
            total_read += len(data_to_append)
        return data
    

    # update the latest image to the newly generated one (overwrite old data)
    def update_latest_image(self, data, ext):
        # remove an image that already exists, IF it exists
        if os.listdir("latest_img/"):
            i = os.listdir("latest_img/")[0]
            os.remove("latest_img/%s" % i)
        
        # write new image to the folder, potentially with a different file extension
        with open("latest_img/latest%s" % ext.decode('utf-8'), "wb") as f:
            f.write(data)
        print("saved an image")
        return 


    # gets the raw image data
    def get_latest_image_data(self):
        img_filename = os.listdir("latest_img/")[0]
        with open("latest_img/%s" % str(img_filename), "rb") as img:
            contents = img.read()
        
        img_mime = self.mime_types[str(img_filename.split(".")[1])]
        return contents, img_mime


    # handles the DNS check that the kindle requires. this is the DNS responder. 
    # AI was used to explain how to write this, no code was generated.
    def handle_dns(self):
        data = self.udp_socket.recvfrom(512)
        data_end_pos = data.find(b"\00"+5) # this is where the question ends

        # LAST FINISHED HERE



    # main
    def run(self):
        self.s.bind((self.ip, int(self.port)))
        self.s.listen()

        # for kindle's dns checks
        self.udp_socket.bind((self.ip, 53))

        try:
            while True:
    
                conn, addr = self.s.accept()
                print('Got connection from %s' % str(addr))

                with conn:
                    h = self.get_headers(conn)
                    lines = h.strip().splitlines()
                    
                    request = lines[0]
                    headers = lines[1:]
                    print("Request info: %s" % request)
                    print(headers)
            
                    # get more info
                    method = request.split(b" ")[0]
                    path = request.split(b" ")[1]
                    http_ver = request.split(b" ")[2]
                    
                    # try and find the content length
                    content_length = 0
                    for i in headers:
                        if i.startswith(b'Content-Length:'):
                            content_length = int(i.split(b" ")[1])
                            break



                    # if just visiting the home page
                    if method == b"GET" and path == b"/":
                        # send basic headers
                        conn.sendall(b'''HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n''')
                        
                        # send the home page
                        conn.sendall(self.get_home_page())
                    


                    # an endpoint so that the kindle can poll it
                    if method == b"GET" and path == b"/img":
                        image_data, image_mime_type = self.get_latest_image_data()

                        #send basic headers
                        conn.sendall(b'''HTTP/1.1 200 OK\r\nContent-Type: %s\r\nConnection: close\r\n\r\n''' % image_mime_type.encode('utf-8'))

                        # send back the image data
                        conn.sendall(image_data)


                    # !!!!!!! KINDLE AMAZON CONNECTIVITY CHECK !!!!!!!
                    if method == b"GET" and path == b"/kindle-wifi/wifistub.html":
                        conn.sendall(b'''HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n''')
                        conn.send(b'81ce4465-7167-4dcb-835b-dcc9e44c112a')
                        # send that or the kindle gets pissy


                    #if trying to POST an image
                    if method == b"POST" and path == b"/":

                        # gets form boundary name (from headers)
                        for i in headers:
                            if i.startswith(b'Content-Type: multipart/form-data; boundary='):
                                form_boundary = i.replace(b"Content-Type: multipart/form-data; boundary=", b"").decode('utf-8')
                                #print(form_boundary)
                                break


                        #gets the body
                        body = self.get_body(conn, content_length)
                        

                        # gets the file extension by also using the OS module for parsing (its easier and not a pain)
                        #file_extension = os.path.splitext(body[body.find(b"filename"):].split(b'"')[1])[1]
                        name = body[body.find(b"filename"):].split(b'"')[1]
                        file_extension = b'.' + name.split(b'.')[-1]
                        

                        #parse the image data from the body, excluding the boundaries and the boundary headers
                        img_data = body[body.find(b'\r\n\r\n')+4:body.find(b'\r\n--'+form_boundary.encode('utf-8')+b'--')]


                        # update the latest available image so the kindle can poll it
                        self.update_latest_image(img_data, file_extension)


                        # send basic headers and the homepage as a response
                        conn.sendall(b'''HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n''')
                        conn.sendall(self.get_home_page())


        #except Exception as e: # bad practise, i prefer the errors to happen.
        #    print(e)
        
        finally:
            self.s.close()




s = Server()
s.run()
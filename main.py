import socket
import os
import select

class Server:
    def __init__(self):
        self.ip = '0.0.0.0'
        self.port = '80'

        self.s = socket.socket()
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        self.data_recv_size = 512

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
        while not (data.endswith(b"\r\n\r\n") or data.endswith(b"\n\n")):
            r = conn.recv(1)
            if not r:
                return b''
            data += r
        return data

    

    # update the latest image to the newly generated one (overwrite old data)
    def update_latest_image(self, conn, size, ext):
        # remove an image that already exists, IF it exists
        if os.listdir("latest_img/"):
            i = os.listdir("latest_img/")[0]
            os.remove("latest_img/%s" % i)
        
        # write new image to the folder, potentially with a different file extension
        #with open("latest_img/latest%s" % ext.decode('utf-8'), "wb") as f:
        #    f.write(data)
        
        self.chunked_write(conn, "latest_img/latest%s" % ext.decode('utf-8'), size)
        print("saved an image")
        return 


    # handles the DNS check that the kindle requires. this is the DNS responder. 
    # AI was used to explain how to write this, no code was generated, apart from which byte values to send.
    def handle_dns(self):
        (data, address) = self.udp_socket.recvfrom(512)
        data_end_pos = data.find(b"\00", 12)+5 # this is where the question ends
        
        q_type = data[data_end_pos-4:data_end_pos-2]
        question = data[12:data_end_pos]
        response = b""

        q_id = data[:2]
        flag = b"\x81\x80"
        q_count = b"\x00\x01"
        answer_count = b"\x00\x00"

        response = q_id + flag + q_count + answer_count + b"\x00\x00\x00\x00" + question

        # if true, they want ipv4 address
        if q_type == b"\x00\x01":
            answer_count = b"\x00\x01"
            name_pointer = b"\xc0\x0c"
            type_and_class = b"\x00\x01\x00\x01"
            cache_time = b"\x00\x00\x00\x3c"
            adrr_len = b"\x00\x04"
            adrr = b"\xc0\xa8\x04\x01"
            
            response = q_id + flag + q_count + answer_count + b"\x00\x00\x00\x00" +question + name_pointer + type_and_class + cache_time + adrr_len + adrr
                
        self.udp_socket.sendto(response, address)


    def chunked_write(self, conn, path, size):
        with open(path, "wb") as f:
            while size > 0:
                chunk = conn.recv(min(self.data_recv_size, size))
                if not chunk:
                    print("client disconnected early, chunked write failed")
                    return False
                f.write(chunk)
                size -= len(chunk)
        return True

    def chuncked_send(self, conn, path):
        with open(path, "rb") as f:
            while True:
                chunk = f.read(self.data_recv_size)
                if not chunk:
                    break
                conn.sendall(chunk)


    # main
    def run(self):
        self.s.bind((self.ip, int(self.port)))
        self.s.listen()

        # for kindle's dns checks
        self.udp_socket.bind((self.ip, 53))

        try:
            while True:
                ready,_,_ = select.select([self.s, self.udp_socket], [],[])

                # handle the dns
                if self.udp_socket in ready:
                    self.handle_dns()
                

                if self.s not in ready:
                    continue

                conn, addr = self.s.accept()
                print('Got connection from %s' % str(addr))

                try:
                    conn.settimeout(5)

                    h = self.get_headers(conn)
                    if h == b'':
                        continue
                    #lines = h.strip().splitlines()
                    lines = h.replace(b"\r\n", b"\n").split(b"\n")
                    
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
                        
                        img_filename = os.listdir("latest_img/")[0]
                        file_path = "latest_img/%s" % img_filename
                        img_mime = self.mime_types[str(img_filename.split(".")[1])]

                        #send basic headers
                        conn.sendall(b'''HTTP/1.1 200 OK\r\nContent-Type: %s\r\nConnection: close\r\n\r\n''' % img_mime.encode('utf-8'))

                        # send back the image data
                        self.chuncked_send(conn, file_path)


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


                        #gets the headers for the multipart
                        part_headers = self.get_headers(conn)
                        if not part_headers:
                            continue


                        # gets the file extension by also using the OS module for parsing (its easier and not a pain)
                        #file_extension = os.path.splitext(body[body.find(b"filename"):].split(b'"')[1])[1]
                        name = part_headers[part_headers.find(b"filename"):].split(b'"')[1]
                        file_extension = b'.' + name.split(b'.')[-1].lower()
                        

                        #parse the image data from the body, excluding the boundaries and the boundary headers
                        #img_data = body[body.find(b'\r\n\r\n')+4:body.find(b'\r\n--'+form_boundary.encode('utf-8')+b'--')]
                        img_size = content_length - len(part_headers) - len(form_boundary) - 8


                        # update the latest available image so the kindle can poll it
                        self.update_latest_image(conn, img_size, file_extension)
                        conn.recv(len(form_boundary) + 8)

                        # send basic headers and the homepage as a response
                        conn.sendall(b'''HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n''')
                        conn.sendall(self.get_home_page())
                except OSError as e:
                    print(e)

                finally:
                    conn.close()

        #except Exception as e: # bad practise, i prefer the errors to happen.
        #    print(e)
        
        finally:
            self.s.close()




s = Server()
s.run()
import framebuf
class SSD1306_I2C(framebuf.FrameBuffer):
    def __init__(self, width, height, i2c, addr=0x3c):
        self.i2c, self.addr = i2c, addr
        self.buffer = bytearray(width * height // 8)
        super().__init__(self.buffer, width, height, framebuf.MONO_VLSB)
        for cmd in (0xae,0x20,0x00,0x40,0xa1,0xa8,height-1,0xc8,0xd3,0,0xda,0x12,0xd5,0x80,0xd9,0xf1,0xdb,0x30,0x81,0xcf,0xa4,0xa6,0x8d,0x14,0xaf):
            self.cmd(cmd)
        self.width, self.height = width, height
        self.fill(0)
        self.show()
    def cmd(self, value):
        self.i2c.writeto(self.addr, bytes((0, value)))
    def show(self):
        for cmd in (0x21,0,self.width-1,0x22,0,self.height//8-1):
            self.cmd(cmd)
        self.i2c.writeto(self.addr, b'\x40' + self.buffer)

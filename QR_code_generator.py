import qrcode

# Data to encode
data = "https://www.amazon.in/?&tag=googhydrabk1-21&ref=pd_sl_5szpgfto9i_e&adgrpid=155259813593&hvpone=&hvptwo=&hvadid=674893540034&hvpos=&hvnetw=g&hvrand=2139336093897703117&hvqmt=e&hvdev=c&hvdvcmdl=&hvlocint=&hvlocphy=9062215&hvtargid=kwd-64107830&hydadcr=14452_2316413&gad_source=1"  # Change this to whatever data you want

# Create QR Code
qr = qrcode.QRCode(
    version=1,  # size of the QR code
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=10,
    border=4,
)

qr.add_data(data)
qr.make(fit=True)

# Create image
img = qr.make_image(fill="black", back_color="white")

# Save image
img.save("qrcode.png")
print("QR Code generated and saved as 'qrcode.png'")

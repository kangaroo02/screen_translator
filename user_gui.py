import cv2
import pyautogui
import numpy as np
import os
import time
import pytesseract
from setting_range import*
import webbrowser

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract'

# variables
gui_size_x = 500
gui_size_y = 800
gui_size_m = 20
cycle_time = 2000

chrome_path = 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe %s --incognito'


def do_nothing(x):
    pass


def image_resize(image, width=None, height=None, inter=cv2.INTER_AREA):
    # initialize the dimensions of the image to be resized and
    # grab the image size
    dim = None
    (h, w) = image.shape[:2]

    # if both the width and height are None, then return the
    # original image
    if width is None and height is None:
        return image

    # check to see if the width is None
    if width is None:
        # calculate the ratio of the height and construct the
        # dimensions
        r = height / float(h)
        dim = (int(w * r), height)

    # otherwise, the height is None
    else:
        # calculate the ratio of the width and construct the
        # dimensions
        r = width / float(w)
        dim = (width, int(h * r))

    # resize the image
    resized = cv2.resize(image, dim, interpolation=inter)

    # return the resized image
    return resized


def image_filter(image, blue_val=255, green_val=255, red_val=255):
    if blue_val == 255 and green_val == 255 and red_val == 255:
        return image

    rows = image.shape[0]
    cols = image.shape[1]

    for r in range(rows):
        for c in range(cols):
            if image[r, c, 0] > blue_val or image[r, c, 1] > green_val or image[r, c, 2] > red_val:
                image[r, c] = (255, 255, 255)

    return image


def user_gui():
    on_setting = True
    on_init_gui = True
    x1, x2, y1, y2 = -1, -1, -1, -1
    prev_text = ""

    start_time = time.time()

    while True:

        if on_init_gui:
            gui_base = np.zeros((gui_size_y + gui_size_m, gui_size_x, 3), np.uint8)
            cv2.namedWindow(winname="UserGUI")
            cv2.createTrackbar("Blue", "UserGUI", 255, 255, do_nothing)
            cv2.createTrackbar("Green", "UserGUI", 255, 255, do_nothing)
            cv2.createTrackbar("Red", "UserGUI", 255, 255, do_nothing)
            cv2.createTrackbar("Threshold", "UserGUI", 175, 255, do_nothing)
            cv2.createTrackbar("Negative", "UserGUI", 0, 1, do_nothing)

            on_init_gui = False

        #  get the desktop stream
        screenshot = pyautogui.screenshot()
        screenshot = np.array(screenshot)
        screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)  # Convert RGB to BGR

        if x1 is not -1:
            #  get and resize crop_img
            crop_img = screenshot[y1:y2, x1:x2]

            #  dealing with the filter
            blue_val = cv2.getTrackbarPos('Blue', 'UserGUI')
            green_val = cv2.getTrackbarPos('Green', 'UserGUI')
            red_val = cv2.getTrackbarPos('Red', 'UserGUI')
            filtered_img = image_filter(crop_img, blue_val, green_val, red_val)

            gray_img = cv2.cvtColor(filtered_img, cv2.COLOR_BGR2GRAY)
            #  check should the image be negative film
            negative_on = cv2.getTrackbarPos('Negative', 'UserGUI')
            threshold_val = cv2.getTrackbarPos('Threshold', 'UserGUI')
            if negative_on == 0:
                ret, binary_img = cv2.threshold(gray_img, threshold_val, 255, cv2.THRESH_BINARY)
            else:
                ret, binary_img = cv2.threshold(gray_img, threshold_val, 255, cv2.THRESH_BINARY_INV)

            #  Words recognition
            # text = pytesseract.image_to_string(binary_img, lang='eng')
            text = pytesseract.image_to_string(binary_img, lang='jpn')
            text = text.replace(" ", "")
            print(text)

            if prev_text != text:
                prev_text = text
                url = 'https://translate.google.com.tw/?sl=ja&tl=zh-TW&op=translate&text={}'.format(text)
                webbrowser.get(chrome_path).open_new(url)

            #  paste the images to GUI
            filtered_img = image_resize(filtered_img, width=gui_size_x)
            if filtered_img.shape[0] > gui_size_y/2:
                filtered_img = image_resize(filtered_img, None, height=int(gui_size_y/2))

            binary_img = image_resize(binary_img, width=gui_size_x)
            if binary_img.shape[0] > gui_size_y/2:
                binary_img = image_resize(binary_img, None, height=int(gui_size_y/2))

            binary_img_3 = cv2.cvtColor(binary_img, cv2.COLOR_GRAY2BGR)

            gui_base = np.zeros((gui_size_y + gui_size_m, gui_size_x, 3), np.uint8)
            gui_base[:filtered_img.shape[0], :filtered_img.shape[1]] = filtered_img
            gui_base[int(gui_size_y / 2) + gui_size_m:int(gui_size_y / 2) + gui_size_m + binary_img_3.shape[0],
            :binary_img_3.shape[1]] = binary_img_3
            # cv2.rectangle(screenshot, pt1=(x1, y1), pt2=(x2, y2), color=(0, 0, 200), thickness=3, lineType=cv2.LINE_AA)
            # cv2.imshow('Computer Vision', screenshot)
            # cv2.imshow("crop", crop_img)
            cv2.imshow("UserGUI", gui_base)

        # print('FPS {}'.format(1 / (time() - start_time)))

        # press 'q with the output window focused to exit.
        # wait 1 ms every loop to process key presses
        key = cv2.waitKey(0)
        if key == ord('q') or key == 27:
            break

        if on_setting or key == ord('r'):
            x1, y1, x2, y2 = setting_range()
            on_setting = False
            on_init_gui = True

        if key == ord('a'):
            continue

        # time.sleep(1)

    print('Done. ')
    cv2.destroyAllWindows()


""" Test Code Here """
user_gui()
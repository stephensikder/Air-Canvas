import cv2
import mediapipe as mp
import numpy as np

cap=cv2.VideoCapture(0)

mpHands=mp.solutions.hands
hands=mpHands.Hands(max_num_hands=1)
mpDraw=mp.solutions.drawing_utils

canvas=None
color=(0,0,255)
prev=None

def fingers_up(hand):
    fingers=[]
    if hand.landmark[8].y<hand.landmark[6].y:
        fingers.append(1)
    else:
        fingers.append(0)

    if hand.landmark[12].y<hand.landmark[10].y:
        fingers.append(1)
    else:
        fingers.append(0)

    return fingers

while True:
    success,img=cap.read()
    if not success:
        break

    img=cv2.flip(img,1)

    if canvas is None:
        canvas=np.zeros_like(img)

    imgRGB=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    results=hands.process(imgRGB)

    h,w,c=img.shape

    colors=[(0,0,255),(0,255,0),(255,0,0)]
    for i,col in enumerate(colors):
        cv2.rectangle(img,(50+i*80,50),(100+i*80,100),col,-1)

    if results.multi_hand_landmarks:
        handLms=results.multi_hand_landmarks[0]

        x=int(handLms.landmark[8].x*w)
        y=int(handLms.landmark[8].y*h)

        thumb_x=int(handLms.landmark[4].x*w)
        thumb_y=int(handLms.landmark[4].y*h)

        fingers=fingers_up(handLms)

        dist=np.hypot(x-thumb_x,y-thumb_y)

        if fingers==[1,1]:
            prev=None
            for i in range(3):
                if 50+i*80<x<100+i*80 and 50<y<100:
                    color=colors[i]

        elif dist<40:
            prev=None
            cv2.circle(canvas,(x,y),35,(0,0,0),-1)
            cv2.circle(img,(x,y),35,(0,0,255),2)

        elif fingers==[1,0]:
            cv2.circle(img,(x,y),8,color,-1)

            if prev is not None:
                new_x=int(prev[0]*0.7+x*0.3)
                new_y=int(prev[1]*0.7+y*0.3)

                cv2.line(canvas,prev,(new_x,new_y),color,10)
                cv2.line(canvas,prev,(new_x,new_y),(255,255,255),2)

                prev=(new_x,new_y)
            else:
                prev=(x,y)

        else:
            prev=None

        mpDraw.draw_landmarks(img,handLms,mpHands.HAND_CONNECTIONS)

    else:
        prev=None

    gray=cv2.cvtColor(canvas,cv2.COLOR_BGR2GRAY)
    _,inv=cv2.threshold(gray,20,255,cv2.THRESH_BINARY_INV)
    inv=cv2.cvtColor(inv,cv2.COLOR_GRAY2BGR)

    img=cv2.bitwise_and(img,inv)
    img=cv2.bitwise_or(img,canvas)

    cv2.putText(img,"Pinch=Erase | 1=Draw | 2=Select",(10,450),
                cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)

    cv2.imshow("Air Canvas",img)

    key=cv2.waitKey(1)&0xFF

    if key==ord('q') or key==27:
        break
    if key==ord('c'):
        canvas=np.zeros_like(img)
    if key==ord('s'):
        cv2.imwrite("drawing.png",canvas)

cap.release()
cv2.destroyAllWindows()
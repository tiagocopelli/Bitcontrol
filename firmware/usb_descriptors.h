#ifndef _USB_DESCRIPTORS_H_
#define _USB_DESCRIPTORS_H_

#include "main.h"

// ------------------- Interfaces -------------------
enum
{
    ITF_NUM_CDC = 0,
    ITF_NUM_CDC_DATA,
    ITF_NUM_KEYBOARD,
    ITF_NUM_TOTAL
};

// ------------------- IDs USB -------------------
#define USB_VID   0xCAFE
#define USB_PID   0x4010 

// ------------------- Endpoints -------------------
#define EPNUM_CDC_NOTIF   0x81
#define EPNUM_CDC_OUT     0x02
#define EPNUM_CDC_IN      0x82
#define EPNUM_KEYBOARD    0x83

// ------------------- HID Config -------------------
#ifndef CFG_TUD_HID_EP_BUFSIZE
#define CFG_TUD_HID_EP_BUFSIZE 64
#endif

//#define HID_ITF_PROTOCOL_KEYBOARD 1  // teclado padrão

#endif // _USB_DESCRIPTORS_H_

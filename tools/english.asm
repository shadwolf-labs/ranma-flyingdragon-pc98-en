; English texts for MAIN.APL. Lies in debugging code that nothing calls (0:2A10-2E99). Build: nasm -f bin tools/english.asm -o tools/english.bin
; A Japanese text or menu line whose first byte is E0-EF is a pointer (3 bytes) to a text in ENGLISH.DAT; the rest of the old text is skipped.
; A cell of a text window (24 dots) holds three letters: cell byte 0 = flags (bit 0 redraw, bit 1 bold, bits 2-7 = letter 3, bits 0-5), byte 1 colour,
; byte 2 = letter 1, byte 3 = letter 2, its bit 7 = letter 3 bit 6. Letter 3 is stored XOR 20h, so that 0 = space.
; Two ordinary letters directly in a scene (not in ENGLISH.DAT) are one cell, too: "ab ".
bits 16
cpu 8086
org 2A10h
BUFEND equ 2E98h
draw:                           ; from 3490: dx = code - 6000h, on the stack: ax, al = flags
  add dh, 60h
  js .jp
  pop ax
  push ax
  push di
  mov ah, al
  shr ah, 1
  shr ah, 1
  mov al, dl
  and al, 80h
  shr al, 1
  or al, ah
  xor al, 20h
  push ax                       ; letter 3
  and dl, 7Fh
  push dx                       ; letter 2
  mov al, dh
  mov di, 967h
  call glyph
  pop ax
  mov di, 968h
  call glyph
  pop ax
  mov di, 969h
  call glyph
  pop di
  jmp 349Eh                     ; pop ax (flags), bold, put on the screen
.jp:
  sub dh, 60h
  mov bx, ds
  mov cx, 945h
  mov ah, 14h
  int 18h
  jmp 3499h
glyph:                          ; al = letter: its 8x16 pattern -> every third byte from ds:di
  push di
  mov dl, al
  mov dh, 80h
  mov bx, ds
  mov cx, 945h
  mov ah, 14h
  int 18h
  pop di
  cld
  mov si, 947h
  mov cx, 16
.l: lodsb
  mov [di], al
  add di, 3
  loop .l
  ret
print:                          ; from 315F: (far pointer to a text ended by 0) -> ax:bx = behind it
  push bp
  mov bp, sp
  les bx, [bp+4]
  mov al, [es:bx]
  and al, 0F0h
  cmp al, 0E0h
  jne .ja
  call load
  push cs
  mov ax, buf
  push ax
  mov byte [cs:triple], 1
  call .old
  add sp, 4
  mov byte [cs:triple], 0
  les bx, [bp+4]
.s: inc bx
  cmp byte [es:bx-1], 0
  jne .s
  mov ax, es
  pop bp
  ret
.ja: pop bp
.old: push bp
  sub sp, 0Ah
  jmp 3163h
cell:                           ; from 3191: one cell of the text at [bp+0E]
  push si
  les si, [bp+0Eh]
  call fetch
  mov [bp+0Eh], si
  pop si
  mov ah, [8FCh]
  and ah, 2
  or al, ah
  push ax
  push dx
  call 42F7h
  add sp, 4
  ret
fetch:                          ; es:si -> dl, dh = cell bytes 2 and 3, al = flags
  mov dx, [es:si]
  inc si
  inc si
  xor al, al
  test dl, 80h
  jnz .r
  mov al, 20h
  cmp byte [cs:triple], 0
  je .x
  mov al, [es:si]
  inc si
.x: xor al, 20h
  mov ah, al
  and ah, 40h
  shl ah, 1
  or dh, ah
  shl al, 1
  shl al, 1
.r: ret
menu:                           ; from 454E: al = number of the line, ds:di = cells, [bp+0C] -> width, lines
  les si, [bp+0Ch]
  mov cl, [es:si]
  inc si
  xor ch, ch
  xor ah, ah
  push cx
  add cx, cx
  mul cx
  add si, ax
  pop cx
  mov al, [es:si]
  and al, 0F0h
  cmp al, 0E0h
  jne .l
  mov bx, si
  call load
  push cs
  pop es
  mov si, buf
  mov byte [cs:triple], 1
.l: call fetch
  or al, 1
  mov [di], al
  mov [di+2], dx
  add di, 4
  loop .l
  mov byte [cs:triple], 0
  ret
load:                           ; es:bx -> pointer: number to the base 255, digits + 1 (first byte + E0h)
  push ax
  push bx
  push cx
  push dx
  push ds
  mov al, [es:bx]
  sub al, 0E0h
  xor ah, ah
  mov cx, 255
  mul cx
  mov dl, [es:bx+1]
  dec dl
  xor dh, dh
  add ax, dx
  mul cx
  mov bl, [es:bx+2]
  dec bl
  xor bh, bh
  add ax, bx
  adc dx, 0
  mov cx, dx
  mov dx, ax
  push cs
  pop ds
  mov byte [buf], 0
  mov bx, [handle]
  or bx, bx
  jnz .have
  push dx
  mov ax, 3D00h
  mov dx, name
  int 21h
  pop dx
  jc .end
  mov [handle], ax
  mov bx, ax
.have:
  mov ax, 4200h
  int 21h
  mov ah, 3Fh
  mov cx, BUFEND - buf
  mov dx, buf
  int 21h
.end:
  pop ds
  pop dx
  pop cx
  pop bx
  pop ax
  ret
triple: db 0
handle: dw 0
name: db 'ENGLISH.DAT', 0
entries: dw draw, print, cell, menu, buf      ; for exe.py; overwritten by the first text
buf equ entries

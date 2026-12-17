.set noreorder
.set noat
# Entry at 39b670. a3..t0 is a half-open byte range, t1 is live.
# The upper 32 bits are irrelevant to the 32-bit guest pointers.
subu $10,$8,$7
sltiu $11,$10,31
beqz $11,miss
lui $12,0x41
lw $12,0xf28($12)
beqz $12,miss
nop
lw $12,0x600($12)
beqz $12,miss
nop
b table
nop
.org 68
table:
lw $11,4($12)
addiu $11,$11,-489
bnez $11,miss
nop
lw $12,8($12)
beqz $12,miss
addiu $13,$zero,489
b scan
nop
miss:
j 0x37af58
nop
.org 136
scan:
lw $14,0($12)
beqz $14,miss
addiu $12,$12,4
lbu $11,8($14)
andi $15,$11,1
bnez $15,heap
srl $11,$11,1
b compare
addiu $15,$14,9
heap:
lw $11,12($14)
b compare
lw $15,16($14)
.org 204
compare:
bne $11,$10,next
addu $24,$7,$zero
byte_loop:
lbu $11,0($15)
lbu $25,0($24)
addiu $15,$15,1
bne $11,$25,next
addiu $24,$24,1
bne $24,$8,byte_loop
nop
b match
nop
.org 272
next:
addiu $13,$13,-1
bnez $13,scan
nop
b miss
nop
match:
lw $11,4($14)
addiu $11,$11,-489
addu $11,$11,$13
bnez $11,miss
nop
b save
addiu $sp,$sp,-96
.org 352
save:
sw $31,80($sp)
sw $4,64($sp)
sw $5,68($sp)
sw $6,72($sp)
sw $9,76($sp)
sw $14,48($sp)
addiu $5,$sp,48
jal 0x37ad80
addiu $4,$sp,32
b decoded
nop
.org 420
decoded:
lbu $8,32($sp)
andi $10,$8,1
bnez $10,long_text
addiu $7,$sp,33
b replace_text
srl $8,$8,1
long_text:
lw $7,40($sp)
b replace_text
lw $8,36($sp)
.org 492
replace_text:
lw $4,64($sp)
lw $5,68($sp)
lw $6,72($sp)
lw $9,76($sp)
jal 0x107860
addu $8,$7,$8
b release
sw $2,52($sp)
.org 556
release:
addiu $4,$sp,32
jal 0x108490
addiu $5,$zero,-1
lw $31,80($sp)
lw $2,52($sp)
jr $31
addiu $sp,$sp,96

.set noreorder
.set noat
# Extended exact C-string lookup. Preserve t7, t8 and t9 for the insert hook.
lui $9,0x39
ori $9,$9,TABLE
next:
lbu $10,0($9)
beqz $10,fallback
addiu $11,$9,1
sltiu $12,$10,255
beqz $12,bridge
addu $12,$8,$zero
b compare
addu $9,$9,$10
.org 68
compare:
lbu $13,0($11)
lbu $14,0($12)
bne $13,$14,retry
addiu $11,$11,1
bnez $13,compare
addiu $12,$12,1
addiu $9,$11,1
jr $ra
addu $2,$9,$zero
.org 136
bridge:
lui $9,0x39
b next
ori $9,$9,SECOND
fallback:
# Actor keys occupy the first field of each 76-byte record.
lui $9,0x37
ori $9,$9,0x3420
actor_check:
addiu $10,$10,-0x40e4
beqz $10,legacy
addu $11,$9,$zero
addiu $9,$9,76
b compare
addu $12,$8,$zero
.org 204
# Construct a render-only string at a0 from the game string at a1.
lw $10,0($5)
andi $11,$10,1
bnez $11,heap
addiu $8,$5,1
andi $10,$10,255
b inspect
srl $10,$10,1
heap:
lw $8,8($5)
b inspect
lw $10,4($5)
.org 272
inspect:
sltiu $11,$10,31
beqz $11,original
nop
beqz $10,original
nop
lbu $11,0($8)
sltiu $11,$11,128
bnez $11,ascii_label
nop
b alias
nop
.org 340
alias:
addu $15,$ra,$zero
jal 0x37ae68
addu $24,$10,$zero
addu $ra,$15,$zero
beqz $2,items
addu $10,$24,$zero
j 0x13b580
addu $5,$2,$zero
original:
j 0x1085d0
nop
.org 408
items:
lui $12,0x41
lw $12,0xf28($12)
beqz $12,original
nop
lw $12,0x600($12)
beqz $12,original
nop
lw $11,4($12)
b count
addiu $11,$11,-489
.org 476
count:
bnez $11,original
nop
lw $12,8($12)
beqz $12,original
addiu $13,$zero,489
b scan
nop
.org 544
scan:
lw $14,0($12)
beqz $14,original
addiu $12,$12,4
lbu $11,8($14)
andi $15,$11,1
bnez $15,large
srl $11,$11,1
b check
addiu $15,$14,9
.org 612
large:
lw $11,12($14)
b check
lw $15,16($14)
advance:
addiu $13,$13,-1
bnez $13,scan
nop
b original
nop
.org 680
check:
bne $11,$10,advance
addu $24,$8,$zero
loop:
lbu $11,0($15)
lbu $25,0($24)
addiu $15,$15,1
bne $11,$25,advance
addiu $24,$24,1
bnez $11,loop
nop
b match
nop
.org 748
match:
lw $11,4($14)
addiu $11,$11,-489
addu $11,$11,$13
bnez $11,original
nop
addiu $sp,$sp,-32
sw $ra,24($sp)
sw $14,16($sp)
b decode
nop
.org 816
decode:
jal 0x37ad80
addiu $5,$sp,16
lw $ra,24($sp)
jr $ra
addiu $sp,$sp,32

retry:
# Only actor addresses end in 3420..40e4. Menu records start at Bxxx.
andi $10,$9,0xffff
sltiu $13,$10,0x40e5
beqz $13,next
nop
b actor_check
nop
.org 884
ascii_label:
lbu $11,0($8)
addiu $12,$zero,50
beq $11,$12,items
addiu $12,$zero,71
beq $11,$12,items
nop
b original
nop

legacy:
lui $9,0x37
j 0x37ae70
ori $9,$9,0xb070

.set noreorder
.set noat
# Entry vectors at 37ad80, 37ad88 and 37ad90.
j item
nop
j profile
nop
j speaker
nop

# a0 is the uninitialized output string. a1 holds an item handle.
# Decode group of eight, skipping up to seven NUL-terminated streams.
item:
lw $8,0($a1)
lw $8,4($8)
sltiu $9,$8,489
beq $9,$zero,original
lui $10,0x37
ori $10,$10,0xb490
srl $9,$8,3
sll $9,$9,1
addu $9,$10,$9
lhu $9,256($9)
andi $8,$8,7
addu $9,$9,$10
beq $8,$zero,begin
addiu $9,$9,384
skip:
lbu $11,0($9)
bne $11,$zero,skip
addiu $9,$9,1
addiu $8,$8,-1
bne $8,$zero,skip
nop
# Private stack buffer for 30 bytes plus NUL and a pending-pair stack.
begin:
addiu $sp,$sp,-96
sw $ra,80($sp)
addiu $11,$sp,16
addiu $12,$sp,48
input:
lbu $13,0($9)
addiu $9,$9,1
expand:
sltiu $14,$13,128
bne $14,$zero,literal
sll $14,$13,1
addu $14,$10,$14
lbu $13,-256($14)
lbu $15,-255($14)
sb $15,0($12)
b expand
addiu $12,$12,1
literal:
sb $13,0($11)
beq $13,$zero,done
addiu $11,$11,1
addiu $14,$sp,48
beq $12,$14,input
nop
lbu $13,-1($12)
b expand
addiu $12,$12,-1
done:
jal 0x13b580
addiu $a1,$sp,16
lw $ra,80($sp)
addu $v0,$zero,$zero
jr $ra
addiu $sp,$sp,96
original:
j 0x1ca1b0
nop

# Exact C-string match. t0 is the input. Only registers 9 through 14 and v0 change.
lookup:
lui $9,0x37
ori $9,$9,0xb07c
next:
lbu $10,0($9)
beq $10,$zero,ret
addu $v0,$zero,$zero
addiu $11,$9,1
addu $9,$9,$10
addu $12,$8,$zero
compare:
lbu $13,0($11)
lbu $14,0($12)
bne $13,$14,next
addiu $11,$11,1
bne $13,$zero,compare
addiu $12,$12,1
addu $v0,$11,$zero
ret:
jr $ra
nop

# Execute displaced prologue. Supply the alias to both text and frame sizing.
speaker:
addiu $sp,$sp,-144
sd $ra,32($sp)
beq $a1,$zero,resume
nop
jal 0x37ae68
addu $8,$a1,$zero
beq $v0,$zero,resume
nop
addu $a1,$v0,$zero
resume:
j 0x1c46f8
nop

# a2 is the original profile field. Never assign to it or store a borrowed pointer.
profile:
lbu $9,0($a2)
andi $9,$9,1
beq $9,$zero,inline
addiu $8,$a2,1
lw $8,8($a2)
inline:
addu $15,$ra,$zero
jal 0x37ae68
nop
beq $v0,$zero,unchanged
addu $ra,$15,$zero
addiu $sp,$sp,-64
sw $ra,48($sp)
sw $a0,32($sp)
sw $a1,36($sp)
sw $a3,40($sp)
addu $a1,$v0,$zero
jal 0x13b580
addiu $a0,$sp,16
lw $a0,32($sp)
lw $a1,36($sp)
lw $a3,40($sp)
jal 0x20e2d0
addiu $a2,$sp,16
addiu $a0,$sp,16
jal 0x108490
addiu $a1,$zero,-1
lw $ra,48($sp)
nop
jr $ra
addiu $sp,$sp,64
unchanged:
j 0x20e2d0
nop

# The game has already resolved any character-dependent form of address.
# a3..t0 is the replacement range. t1 is part of the original argument list.
insert:
addu $24,$8,$zero
addu $25,$9,$zero
addu $15,$ra,$zero
jal 0x37ae68
addu $8,$a3,$zero
addu $8,$24,$zero
beq $v0,$zero,insert_done
addu $ra,$15,$zero
lbu $10,-1($9)
beq $10,$zero,insert_done
lbu $11,-2($9)
addu $a3,$v0,$11
addu $8,$a3,$10
insert_done:
j 0x107860
addu $9,$25,$zero

# a1 is a local menu record. Only change the two copied text fields.
menu:
addiu $sp,$sp,-32
sw $ra,16($sp)
sw $a0,20($sp)
sw $a1,24($sp)
jal 0x37afcc
addiu $a0,$a1,4
lw $a0,24($sp)
jal 0x37afcc
addiu $a0,$a0,16
lw $ra,16($sp)
lw $a0,20($sp)
lw $a1,24($sp)
j 0x186ee0
addiu $sp,$sp,32

# First string in each vector. Look for a cast key and an English separator.
# header at 0x37afcc
lw $8,4($a0)
beq $8,$zero,skip_title
nop
lw $a0,8($a0)
lw $8,0($a0)
andi $8,$8,1
beq $8,$zero,skip_title
nop
lw $8,8($a0)
lui $9,0x37
ori $9,$9,0xb07c
try_key:
lbu $10,0($9)
beq $10,$zero,skip_title
addiu $11,$9,1
addu $9,$9,$10
lbu $10,-1($9)
beq $10,$zero,skip_title
addu $12,$8,$zero
try_byte:
lbu $13,0($11)
lbu $14,0($12)
beq $13,$zero,separator
addiu $11,$11,1
bne $13,$14,try_key
addiu $12,$12,1
b try_byte
nop
separator:
addiu $13,$zero,32
bne $13,$14,try_key
nop
lbu $14,1($12)
addiu $15,$zero,45
bne $15,$14,try_key
nop
lbu $14,2($12)
bne $13,$14,try_key
nop
# Replace just the key in the owned copy using string::replace.
subu $a2,$12,$8
addu $a3,$11,$zero
addu $a1,$zero,$zero
addiu $8,$9,-3
j 0x107860
addu $9,$zero,$zero
skip_title:
jr $ra
nop

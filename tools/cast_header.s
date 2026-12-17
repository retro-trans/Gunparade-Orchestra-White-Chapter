.set noreorder
.set noat
# header at 0x37afcc
lw $8,4($a0)
beq $8,$zero,skip_title
nop
lw $a0,8($a0)
lw $8,0($a0)
andi $8,$8,1
beq $8,$zero,skip_title
lui $9,0x37
lw $8,8($a0)
ori $9,$9,0xb070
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
addiu $15,$zero,45
lbu $14,1($12)
bne $15,$14,try_key
nop
lbu $14,2($12)
bne $13,$14,try_key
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

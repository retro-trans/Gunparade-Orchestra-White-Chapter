.set noat
# Renderer only. a0/s7 hold the original pointer and length. Bypass long
# messages and reserve 32 bytes for a key plus 512 for the display copy.
sltiu $3,$23,448
beqz $3,done
addiu $6,$sp,208
addu $5,$4,$zero
addu $7,$4,$23
scan:
beq $5,$7,finish
addiu $8,$sp,176
addiu $24,$zero,0
b collect
addu $25,$5,$zero
.org 68
collect:
addiu $9,$25,1
sltu $10,$9,$7
beqz $10,lookup
lbu $11,0($25)
sltiu $10,$11,129
bnez $10,lookup
addiu $10,$11,-129
lbu $12,1($25)
b classify
addiu $13,$12,-64
.org 136

pair:
addu $10,$8,$24
sb $11,0($10)
sb $12,1($10)
addiu $24,$24,2
sltiu $10,$24,30
bnez $10,collect
addiu $25,$25,2
b lookup
nop
.org 204
lookup:
beqz $24,single
addu $9,$8,$24
jal 0x37ae68
sb $zero,0($9)
bnez $2,emit
nop
b equipment
lui $9,0x3a
single:
b copy
addiu $25,$5,1
.org 272
copy:
lbu $10,0($5)
addiu $5,$5,1
sb $10,0($6)
bne $5,$25,copy
addiu $6,$6,1
check:
addiu $10,$sp,672
sltu $10,$6,$10
beqz $10,done
nop
b scan
nop
.org 340
emit:
lbu $10,0($2)
beqz $10,check
addu $5,$25,$zero
sb $10,0($6)
addiu $2,$2,1
b emit
addiu $6,$6,1
finish:
sb $zero,0($6)
addiu $4,$sp,208
b done
subu $23,$6,$4
.org 408
done:
complete:
j 0x212ec8
sw $4,160($sp)
equipment:
ori $10,$9,0x9760
entry:
lhu $11,0($10)
beqz $11,copy
addu $12,$8,$zero
addu $11,$9,$11
b compare
addiu $10,$10,4
.org 476
compare:
lbu $13,0($11)
lbu $14,0($12)
bne $13,$14,entry
addiu $11,$11,1
bnez $13,compare
addiu $12,$12,1
lhu $2,-2($10)
b emit
addu $2,$9,$2

.org 536
classify:
bnez $10,pair
addiu $14,$12,-168
beqz $14,punctuation
lbu $14,2($25)
bnez $13,pair
sltiu $14,$14,130
beqz $14,pair
nop
punctuation:
bnez $24,lookup
nop
b copy
addiu $25,$5,2

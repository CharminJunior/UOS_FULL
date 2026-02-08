import re

# --- การตั้งค่าพื้นฐาน ---
TYPE = {'C': 0x00, 'N': 0x01, 'V': 0x02}
OPCODE = {
    'NOP': 0x00, 'PRINT': 0x01, 'LET': 0x02, 'GOTO': 0x03, 'DELAY': 0x04,
    'ADD': 0x05, 'SUB': 0x06, 'IMUL': 0x07, 'IDIV': 0x08,
    'MOV': 0x09, 'IF': 0x0A, 'SET': 0x0B, 'PWM': 0x0C,
    'INP': 0x0D, 'OUT': 0x0E, 'PUP': 0x0F,
    'RD': 0x10, 'WR': 0x11, 'NOT': 0x12,
    'END': 0xFF
}
IF_OP = {'==': 0x00, '<': 0x01, '>': 0x02, '<=': 0x03, '>=': 0x04, '!=': 0x05}

def clean_token(token):
    # กรองตัวอักษรไทยหรือขยะที่อาจติดมาจากการพิมพ์
    return re.sub(r'[^A-Z0-9#$@_=\[\]<>!]', '', token.upper())

def compile_to_bytecode(source_code):
    lines = source_code.strip().split('\n')
    line_addresses = {}
    current_byte_offset = 0
    instructions = []

    # --- PASS 1: คำนวณตำแหน่ง Address ของแต่ละบรรทัด ---
    for i, raw_line in enumerate(lines):
        line = raw_line.split('//')[0].strip() # ตัด comment
        if not line: continue
        
        parts = [clean_token(p) for p in line.split()]
        if not parts: continue
        
        # บันทึก Address เริ่มต้นของบรรทัดนี้ (นับตามลำดับบรรทัดที่มีคำสั่งจริง)
        line_addresses[len(instructions)] = current_byte_offset
        
        # คำนวณขนาด Byte ของบรรทัดนี้
        size = 0
        for p in parts:
            if p in OPCODE: size += 1
            elif p in IF_OP: size += 1
            elif p.startswith('N'): size += 3 # 0x01 + 2 bytes
            elif p.startswith('V'): size += 2 # 0x02 + 1 byte
            elif p.startswith('#'): size += 2 # 2 bytes
            elif p.startswith('$'): size += 2 # Address (2 bytes)
            elif p.isdigit(): size += 1       # 1 byte
            else: size += 1                   # default 1 byte
            
        current_byte_offset += size
        instructions.append(parts)

    # --- PASS 2: แปลงเป็น Bytecode ---
    final_bytecode = []
    
    for i, parts in enumerate(instructions):
        for p in parts:
            if p in OPCODE:
                final_bytecode.append(OPCODE[p])
            elif p in IF_OP:
                final_bytecode.append(IF_OP[p])
            elif p.startswith('N'):
                val = int(p[1:])
                final_bytecode.append(TYPE['N'])
                final_bytecode.extend(val.to_bytes(2, 'big'))
            elif p.startswith('V'):
                val = int(p[1:])
                final_bytecode.append(TYPE['V'])
                final_bytecode.append(val & 0xFF)
            elif p.startswith('#'):
                val = int(p[1:])
                final_bytecode.extend(val.to_bytes(2, 'big'))
            elif p.startswith('$'):
                line_index = int(p[1:])
                # ดึง address ของบรรทัดที่ระบุมาใส่ (เป็น 2 byte)
                addr = line_addresses.get(line_index, 0)
                final_bytecode.extend(addr.to_bytes(2, 'big'))
            elif p.isdigit():
                final_bytecode.append(int(p) & 0xFF)
            else:
                # กรณีอื่นๆ ที่หลุดมา
                try: final_bytecode.append(int(p) & 0xFF)
                except: pass

    # แสดงผลแบบคั่นด้วยลูกน้ำ ยกเว้นตัวสุดท้าย
    return ', '.join(f'0x{b:02X}' for b in final_bytecode)

# --- ตัวอย่างการเขียนโค้ดตามเงื่อนไขใหม่ ---
code = """
OUT N10
MOV V5 N255
PWM N10 V5
DELAY N2
SUB V5 N1
IF V5 > N0 $2
MOV V5 N0
PWM N10 V5
DELAY N2
ADD V5 N1
IF V5 < N255 $7
GOTO $1
END
"""

result = compile_to_bytecode(code)
print("--- Bytecode Output ---")
print(result)
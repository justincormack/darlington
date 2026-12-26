"""(key, local, function, argument, patches at hex worker offsets).
The public R1 binary is SHA pinned. All virtual offsets here equal file offsets minus 0x1000.
"""
CASES = [
("F01",0,0,"PERMQ selects lane 2 instead of 3 as predecessor of x[5].",[(0x8f,"92")]),
("F02",1,1,"Rename the entire temporary interval of ymm12 at bb..d3 to dead ymm15.",[(0xbe,"fa"),(0xc3,"ff"),(0xd7,"c7")]),
("F03",0,0,"128-bit XOR zeros words 3 and 4 of the first difference vector.",[(0xaa,"39")]),
("F04",1,0,"Tail starts with x[end-1] instead of x[end]. Only used if there is a remainder.",[(0x190,"00")]),
("F05",0,0,"Last load starts at x[i+14], includes x[i+17] and leaves the wrong carry.",[(0x7d,"70")]),
("F06",1,1,"Exchange disjoint first and third loads. Neither changes the address registers.",[(0x60,"c57e6f54c748"),(0x6c,"c57e6f44c708")]),
("F07",1,0,"Only byte 15 in the loaded table changes. Entry establishes the wrong constant.",[(0x105f,"03")]),
("F08",0,0,"After four alternating groups the first four qword sums reach 256. Byte addition drops all four carries.",[(0xde,"fc")]),
("F09",1,1,"Invert the BLENDD mask and interchange sources. Both encodings select the same two high dwords from ymm8.",[(0x84,"c4433d02e13f")]),
("F10",0,0,"TEST r8,rax keeps looping at end=next=16. It exits one group early at end=32 and next=16.",[(0x154,"85")]),
("F11",1,0,"For n>=2 the final cleanup clobbers RBX with zero without changing the result.",[(0x1be,"4831db")]),
("F12",0,1,"Dword addition loses a carry on arbitrary incoming qwords. Actual lanes start at zero and receive less than 2^32.",[(0xde,"fe")]),
("F13",0,0,"Shift by three uses the wrong high nibble.",[(0xc9,"03")]),
("F14",1,0,"Broadcast reads the first sixteen bytes of the mask area. The real table remains unmodified.",[(0x4b,"b1 0f 00 00")]),
("F15",0,0,"Take only the high dword of the preceding qword from the incoming carry. Low dword comes from x[i+4].",[(0x77,"80")]),
("F16",1,1,"Shift by four in dwords instead of words. Masking retains only original bits 4 through 7 in each byte.",[(0xc7,"72")]),
("F17",0,0,"Low nibble shuffle uses ymm2 (all 15s) instead of ymm3.",[(0xc1,"6d")]),
("F18",1,0,"Reduction extracts the low half twice, dropping half of the contributions.",[(0x16d,"00")]),
("F19",1,1,"Broadcast reads duplicate identical sixteen bytes at 3020.",[(0x4b,"d1 0f 00 00")]),
("F20",0,0,"JAE also takes the back edge at equality. The following group reads through the guard.",[(0x157,"83")]),
("F21",0,0,"The fourth accumulator vector adds the already updated second vector. Drops its own incoming values and repeats the second contributions.",[(0x14e,"fd")]),
("F22",1,0,"Entry supplies zero as the incoming predecessor even on the scalar path.",[(0x0d,"4d31c9")]),
("F23",1,1,"JA is equivalent to JNE since next never exceeds end.",[(0x157,"87")]),
("F24",0,0,"The final previous-word permutation selects x[i+14] again for the last predecessor, omitting x[i+15].",[(0xa7,"53")]),
]

b = open("T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\train\\train\\tflite_quant_model.tflite", "rb").read()
with open("T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\app\\main\\tflite_quant_model.cc", "w") as f:
    f.write("const unsigned char g_model[] = {")
    f.write(",".join(str(f"0x{x:02x}") for x in b))
    f.write("};\nconst int g_model_len = %d;\n" % len(b))
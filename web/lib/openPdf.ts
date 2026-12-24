export function openPdf(file: File) {
  // กำหนดชนิดเป็น PDF เสมอ เพื่อไม่ให้เบราว์เซอร์รันไฟล์ปลอมเป็นหน้าเว็บ
  const pdf = new Blob([file], { type: "application/pdf" });
  window.open(URL.createObjectURL(pdf), "_blank");
}

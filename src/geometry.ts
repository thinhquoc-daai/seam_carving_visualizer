export function canvasPixel(
  clientX: number,
  clientY: number,
  rect: { left: number; top: number; width: number; height: number },
  imageWidth: number,
  imageHeight: number,
) {
  if (rect.width <= 0 || rect.height <= 0 || imageWidth < 1 || imageHeight < 1)
    throw new Error("Kích thước canvas không hợp lệ.");
  return {
    x: Math.min(
      imageWidth - 1,
      Math.max(
        0,
        Math.floor(((clientX - rect.left) * imageWidth) / rect.width),
      ),
    ),
    y: Math.min(
      imageHeight - 1,
      Math.max(
        0,
        Math.floor(((clientY - rect.top) * imageHeight) / rect.height),
      ),
    ),
  };
}
export function fitScale(
  frameWidth: number,
  frameHeight: number,
  imageWidth: number,
  imageHeight: number,
) {
  return Math.min(frameWidth / imageWidth, frameHeight / imageHeight);
}
export function focusWindowOrigin(
  focusX: number,
  focusY: number,
  width: number,
  height: number,
  cols: number,
  rows: number,
) {
  return {
    x: Math.min(
      Math.max(0, width - cols),
      Math.max(0, focusX - Math.floor(cols / 2)),
    ),
    y: Math.min(
      Math.max(0, height - rows),
      Math.max(0, focusY - Math.floor(rows / 2)),
    ),
  };
}
export function viewportDisplayRect(
  x: number,
  y: number,
  width: number,
  height: number,
  imageWidth: number,
  imageHeight: number,
  displayWidth: number,
  displayHeight: number,
) {
  return {
    left: (x * displayWidth) / imageWidth,
    top: (y * displayHeight) / imageHeight,
    width: (width * displayWidth) / imageWidth,
    height: (height * displayHeight) / imageHeight,
  };
}

export const metadata = { title: "ShopEasy Support" };

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, fontFamily: "system-ui, sans-serif", background: "#f3f4f6" }}>
        {children}
      </body>
    </html>
  );
}

declare namespace JSX {
  interface IntrinsicElements {
    webview: React.DetailedHTMLProps<
      React.HTMLAttributes<HTMLElement> & {
        src?: string;
        nodeintegration?: boolean;
        nodeintegrationinsubframes?: boolean;
        webpreferences?: string;
        partition?: string;
        allowpopups?: boolean;
        preload?: string;
      },
      HTMLElement
    >;
  }
}

interface WebViewElement extends HTMLElement {
  src: string;
  reload(): void;
  loadURL(url: string): void;
  canGoBack(): boolean;
  canGoForward(): boolean;
  goBack(): void;
  goForward(): void;
  stop(): void;
  getURL(): string;
  getTitle(): string;
  addEventListener(event: string, listener: EventListener): void;
  removeEventListener(event: string, listener: EventListener): void;
}
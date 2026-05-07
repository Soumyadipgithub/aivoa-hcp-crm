import InteractionForm from "./components/InteractionForm";
import ChatPanel from "./components/ChatPanel";

export default function App() {
  return (
    <div className="app">
      <div className="split">
        <section className="card form-card">
          <h1 className="page-title">Log HCP Interaction</h1>
          <h2 className="card-title">Interaction Details</h2>
          <InteractionForm />
        </section>
        <section className="card chat-card">
          <ChatPanel />
        </section>
      </div>
    </div>
  );
}

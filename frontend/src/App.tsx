import { useEffect, useRef } from "react";
import { COLOR } from "./theme";
import Sidebar from "./components/layout/Sidebar";
import TopBar from "./components/layout/TopBar";
import ChatTab from "./components/chat/ChatTab";
import DocsTab from "./components/docs/DocsTab";
import GuideTab from "./components/guide/GuideTab";
import AdminTab from "./components/admin/AdminTab";
import ConfirmDialog from "./components/modals/ConfirmDialog";
import DocViewerModal from "./components/modals/DocViewerModal";
import LlmConfigModal from "./components/modals/LlmConfigModal";
import LoginScreen from "./components/auth/LoginScreen";
import Toast from "./components/common/Toast";
import { useAppStore } from "./store/useAppStore";
import { formulaLinkTarget } from "./services/formulaLink";

export default function App() {
  const { state, actions } = useAppStore();
  // Link "#huong-dan/<phần>" ở bất kỳ màn hình nào mở trang Hướng dẫn đúng phần đó;
  // link "#cong-thuc/<tài liệu>/<công thức>" (chat gửi cho quản trị) mở công thức chờ duyệt.
  const goRef = useRef(actions.go);
  goRef.current = actions.go;
  const openFormulaRef = useRef(actions.openFormula);
  openFormulaRef.current = actions.openFormula;
  useEffect(() => {
    const sync = () => {
      if (window.location.hash.startsWith("#huong-dan/")) goRef.current("guide");
      const formula = formulaLinkTarget(window.location.hash);
      if (formula) {
        // Xoá hash để bấm lại cùng link vẫn phát hashchange.
        window.history.replaceState(null, "", window.location.pathname + window.location.search);
        openFormulaRef.current(formula.documentId, formula.formulaId);
      }
    };
    sync();
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, []);
  const { auth } = state;
  // Tab Quản trị chỉ cho quản trị: đổi sang người dùng khác (đăng xuất, hết phiên) thì quay về Trò chuyện.
  const onAdminTabWithoutAdmin = state.tab === "admin" && auth.user?.role !== "admin";
  useEffect(() => {
    if (onAdminTabWithoutAdmin) goRef.current("chat");
  }, [onAdminTabWithoutAdmin]);

  // Đăng nhập bắt buộc: đang khôi phục phiên thì để trống (tránh nháy màn hình đăng nhập),
  // chưa có người dùng thì chỉ hiện màn hình đăng nhập.
  if (auth.enabled && !auth.user) {
    if (!auth.restoreDone) return <div aria-busy="true" style={{ minHeight: "100vh", background: COLOR.bg }} />;
    return (
      <>
        <LoginScreen busy={auth.loginBusy} error={auth.loginError} notice={auth.loginNotice} onSubmit={actions.submitLogin} />
        <Toast toast={state.toast} />
      </>
    );
  }

  return (
    <div
      style={{
        zoom: 0.88,
        height: "calc(100vh / 0.88)",
        width: "100%",
        background: COLOR.bg,
        fontSize: "16px",
        color: COLOR.textPrimary,
        overflow: "hidden",
        display: "flex",
        flexDirection: "column",
      }}
      className="font-sans"
    >
      <div style={{ flex: 1, minHeight: 0, display: "flex", overflow: "hidden" }}>
        <Sidebar state={state} actions={actions} />

        <div style={{ flex: 1, minWidth: 0, minHeight: 0, display: "flex", flexDirection: "column", overflow: "hidden" }}>
          <TopBar
            tab={state.tab}
            llmStatus={state.llmStatus}
            onGo={actions.go}
            onOpenLlm={actions.openLlmConfig}
            auth={state.auth}
            onLogout={actions.logout}
            docName={state.tab === "docs" ? state.viewingDoc?.name : undefined}
          />

          {state.tab === "chat" && <ChatTab state={state} actions={actions} />}
          {state.tab === "docs" && <DocsTab state={state} actions={actions} />}
          {state.tab === "guide" && <GuideTab state={state} actions={actions} />}
          {state.tab === "admin" && auth.user?.role === "admin" && <AdminTab currentUserId={auth.user.id} />}
        </div>
      </div>

      {/* overlays */}
      {/* Trong tab Tài liệu, việc xem tài liệu hiển thị NGAY trong khung (DocsTab renders DocViewerPanel) —
          hộp thoại nổi này chỉ dùng khi mở tài liệu gốc từ trích dẫn trong tab Trò chuyện. */}
      <DocViewerModal
        viewingDoc={state.tab !== "docs" ? state.viewingDoc : null}
        onClose={actions.closeViewer}
        onDownload={() => state.viewingDoc && actions.downloadDoc(state.viewingDoc.code)}
      />
      <LlmConfigModal
        open={state.llmConfigOpen}
        llm={state.llm}
        testing={state.llmTesting}
        result={state.llmTestResult}
        onClose={actions.closeLlmConfig}
        onChange={actions.setLlm}
        onTest={actions.testLlm}
        onSave={actions.saveLlm}
      />
      <ConfirmDialog conv={state.confirmDelete} onYes={actions.confirmDeleteYes} onNo={actions.confirmDeleteNo} />
      <Toast toast={state.toast} />
    </div>
  );
}

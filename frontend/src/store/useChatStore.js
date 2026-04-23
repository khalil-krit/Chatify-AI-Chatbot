import { create } from "zustand";
import { axiosInstance } from "../lib/axios";
import toast from "react-hot-toast";
import { useAuthStore } from "./useAuthStore";

export const useChatStore = create((set, get) => ({
  allContacts: [],
  chats: [],
  messages: [],
  activeTab: "chats",
  selectedUser: null,
  isUsersLoading: false,
  isMessagesLoading: false,
  isAiTyping: false,
  isSoundEnabled: JSON.parse(localStorage.getItem("isSoundEnabled")) === true,

  toggleSound: () => {
    localStorage.setItem("isSoundEnabled", !get().isSoundEnabled);
    set({ isSoundEnabled: !get().isSoundEnabled });
  },

  setActiveTab: (tab) => set({ activeTab: tab }),
  setSelectedUser: (selectedUser) => set({ selectedUser }),

  getAllContacts: async () => {
    set({ isUsersLoading: true });
    try {
      const res = await axiosInstance.get("/messages/contacts");
      // Put AI Bot at the top
      const sortedContacts = res.data.sort((a, b) => {
        if (a.email === "ai.bot@chatify.com") return -1;
        if (b.email === "ai.bot@chatify.com") return 1;
        return 0;
      });
      set({ allContacts: sortedContacts });
    } catch (error) {
      toast.error(error.response.data.message);
    } finally {
      set({ isUsersLoading: false });
    }
  },
  getMyChatPartners: async () => {
    set({ isUsersLoading: true });
    try {
      const res = await axiosInstance.get("/messages/chats");
      // Put AI Bot at the top
      const sortedChats = res.data.sort((a, b) => {
        if (a.email === "ai.bot@chatify.com") return -1;
        if (b.email === "ai.bot@chatify.com") return 1;
        return 0;
      });
      set({ chats: sortedChats });
    } catch (error) {
      toast.error(error.response.data.message);
    } finally {
      set({ isUsersLoading: false });
    }
  },

  getMessagesByUserId: async (userId) => {
    set({ isMessagesLoading: true });
    try {
      const res = await axiosInstance.get(`/messages/${userId}`);
      set({ messages: res.data });
    } catch (error) {
      toast.error(error.response?.data?.message || "Something went wrong");
    } finally {
      set({ isMessagesLoading: false });
    }
  },

  sendMessage: async (messageData) => {
    const { selectedUser } = get();
    const { authUser } = useAuthStore.getState();

    console.log("[Chat] Sending message to:", selectedUser.fullName);
    const tempId = `temp-${Date.now()}`;

    const optimisticMessage = {
      _id: tempId,
      senderId: authUser._id,
      receiverId: selectedUser._id,
      text: messageData.text,
      image: messageData.image,
      createdAt: new Date().toISOString(),
      isOptimistic: true,
    };

    // Update UI immediately
    set((state) => ({
      messages: [...state.messages, optimisticMessage],
      isAiTyping: selectedUser.email === "ai.bot@chatify.com" ? true : state.isAiTyping,
    }));

    try {
      const res = await axiosInstance.post(`/messages/send/${selectedUser._id}`, messageData);
      console.log("[Chat] Message sent successfully, server returned:", res.data._id);

      set((state) => ({
        // Replace optimistic message with the real one from server
        messages: state.messages.map((m) => (m._id === tempId ? res.data : m)),
      }));
    } catch (error) {
      console.error("[Chat] Failed to send message:", error);
      set((state) => ({
        // Remove optimistic message on failure
        messages: state.messages.filter((m) => m._id !== tempId),
        isAiTyping: false,
      }));
      toast.error(error.response?.data?.message || "Something went wrong");
    }
  },

  subscribeToMessages: () => {
    const { selectedUser, isSoundEnabled } = get();
    if (!selectedUser) return;

    const socket = useAuthStore.getState().socket;

    socket.on("newMessage", (newMessage) => {
      console.log("[Socket] New message received from:", newMessage.senderId);
      const isMessageSentFromSelectedUser = newMessage.senderId === selectedUser._id;
      if (!isMessageSentFromSelectedUser) return;

      // Update state using functional set to avoid race conditions
      set((state) => {
        // Prevent duplicate messages (in case socket and POST return same message)
        const exists = state.messages.some((m) => m._id === newMessage._id);
        if (exists) return state;

        console.log("[Socket] Adding message to chat:", newMessage._id);
        return {
          messages: [...state.messages, newMessage],
          isAiTyping: selectedUser.email === "ai.bot@chatify.com" ? false : state.isAiTyping,
        };
      });

      if (isSoundEnabled) {
        const notificationSound = new Audio("/sounds/notification.mp3");

        notificationSound.currentTime = 0; // reset to start
        notificationSound.play().catch((e) => console.log("Audio play failed:", e));
      }
    });
  },

  unsubscribeFromMessages: () => {
    const socket = useAuthStore.getState().socket;
    socket.off("newMessage");
  },
}));

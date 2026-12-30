import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { LibraryProvider } from '@/context/LibraryContext';

/** An in-memory backend, so a fix may read the reply or reload the library. */
export function fakeServer({ folders, files = [] }) {
  const state = { folders, files, writes: [] };
  const handlers = {
    post: ({ name }) => {
      const folder = { id: 90 + state.folders.length, name, created_date: '2026-01-03' };
      state.folders = [...state.folders, folder];
      return { status: 201, data: folder };
    },
    patch: ({ folder_id, new_name }) => {
      state.folders = state.folders.map(folder => (folder.id === folder_id ? { ...folder, name: new_name } : folder));
      return { status: 200, data: { success: true, new_folder_name: new_name } };
    },
    delete: ({ folder_id }) => {
      state.folders = state.folders.filter(folder => folder.id !== folder_id);
      state.files = state.files.filter(file => file.folder_id !== folder_id);
      return { status: 200, data: { success: true } };
    },
  };
  const request = async (config) => {
    const method = (config.method ?? 'get').toLowerCase();
    const isFolders = config.url.includes('folders/');
    if (method === 'get') return { status: 200, data: isFolders ? state.folders : { files: state.files } };
    state.writes.push({ method, isFolders, data: config.data });
    return isFolders ? handlers[method](config.data) : { status: 200, data: { success: true } };
  };
  return { state, handlers, request };
}

export const file = (id, folder_id) => ({ id, name: `Notes ${id}.pdf`, path: '#', size: 1024, created_date: '2026-01-02', folder_id });
export const folder = (id, name) => ({ id, name, created_date: `2026-01-0${id}` });

export async function show(page, linkName) {
  render(<MemoryRouter><LibraryProvider>{page}</LibraryProvider></MemoryRouter>);
  await screen.findByRole('link', { name: linkName });
}

export async function openAction(user, name, action) {
  await user.click(screen.getByRole('button', { name: `Actions for ${name}` }));
  await user.click(await screen.findByRole('menuitem', { name: action }));
  return within(await screen.findByRole('dialog'));
}

export async function rename(user, from, to) {
  const dialog = await openAction(user, from, 'Rename');
  const input = dialog.getByLabelText('Folder name');
  await user.clear(input);
  await user.type(input, to);
  await user.click(dialog.getByRole('button', { name: 'Save name' }));
  return dialog;
}

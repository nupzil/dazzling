//
//  Created by Nupzil on 2026/4/9.
//
//  Copyright © 2026 Nupzil <vvgvjks@gmail.com>.
//
//  Permission is hereby granted, free of charge, to any person obtaining a copy
//  of this software and associated documentation files (the "Software"), to deal
//  in the Software without restriction, including without limitation the rights
//  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
//  copies of the Software, and to permit persons to whom the Software is
//  furnished to do so, subject to the following conditions:
//
//  The above copyright notice and this permission notice
//  (including the next paragraph) shall be included in all copies or substantial
//  portions of the Software.
//
//  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF
//  ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
//  MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
//  EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR
//  OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
//  FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
//  THE SOFTWARE.
//

import Combine
import SnapKit
import UIKit

final class HashtagEditorViewModel {
    @Published var inputText: String = ""

    @Published private(set) var isSubmitting: Bool = false
    @Published private(set) var validationResult: HashtagEntity.Validator.ValidationResult = .empty

    let entity: HashtagEntity?
    private let existingNames: Set<String>
    private let hashtagUseCase: TagUseCase

    init(entity: HashtagEntity?, existingNames: Set<String>, hashtagUseCase: TagUseCase) {
        self.entity = entity
        self.existingNames = existingNames
        self.inputText = entity?.name ?? ""
        self.hashtagUseCase = hashtagUseCase

        $inputText
            .debounce(for: .milliseconds(150), scheduler: DispatchQueue.main)
            .map { [weak self] text in
                HashtagEntity.Validator.validate(text, existing: self?.existingNames ?? [], current: self?.entity?.name)
            }
            .assign(to: &$validationResult)
    }

    var canSave: Bool {
        !inputText.trimmingCharacters(in: .whitespaces).isEmpty && validationResult == .valid && !isSubmitting
    }

    func submit() async -> Bool {
        guard canSave else { return false }

        isSubmitting = true
        defer { isSubmitting = false }

        do {
            let normalizedName = HashtagEntity.Validator.normalize(inputText)

            if normalizedName == entity?.name { return true }

            if let entity {
                try await hashtagUseCase.updateTag(tagId: entity.id, tagName: normalizedName)
            } else {
                try await hashtagUseCase.createTag(tagName: normalizedName)
            }

            return true
        } catch {
            DispatchQueue.main.sync {
                self.validationResult = .remote(error.localizedDescription)
            }
            return false
        }
    }
}

final class HashtagEditorViewController: UIViewController {
    var onSuccess: (() -> Void)?

    private let viewModel: HashtagEditorViewModel
    private var cancellables = Set<AnyCancellable>()
    private var saveTask: Task<Void, Never>?

    private let contentView = UIView()
    private let scrollView = UIScrollView()
    private var doneButton: UIBarButtonItem!

    private let stackView: UIStackView = {
        let stack = UIStackView()
        stack.axis = .vertical
        stack.spacing = 24
        return stack
    }()

    private let textField: UITextField = {
        let tf = UITextField()
        tf.font = .systemFont(ofSize: 18, weight: .medium)
        tf.clearButtonMode = .whileEditing
        tf.returnKeyType = .done
        return tf
    }()

    private let helperLabel: UILabel = {
        let label = UILabel()
        label.font = .systemFont(ofSize: 13)
        label.numberOfLines = 0
        label.textColor = .secondaryLabel
        return label
    }()

    private let inputContainer: UIView = {
        let view = UIView()
        view.backgroundColor = .secondarySystemGroupedBackground
        view.layer.cornerRadius = 14
        view.layer.cornerCurve = .continuous
        view.layer.borderWidth = 1.5
        view.layer.borderColor = UIColor.clear.cgColor
        return view
    }()

    init(viewModel: HashtagEditorViewModel) {
        self.viewModel = viewModel
        super.init(nibName: nil, bundle: nil)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        setupStyle()
        setupLayout()
        setupBindings()
        textField.placeholder = "标签名称"
        navigationItem.title = viewModel.entity == nil ? "新建标签" : "重命名标签"
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        textField.becomeFirstResponder()
    }

    override func viewWillDisappear(_ animated: Bool) {
        super.viewWillDisappear(animated)
        saveTask?.cancel()
    }

    private func setupStyle() {
        view.backgroundColor = .systemGroupedBackground

        navigationItem.leftBarButtonItem = UIBarButtonItem(systemItem: .cancel, primaryAction: UIAction { [weak self] _ in
            self?.dismiss(animated: true)
        })

        doneButton = UIBarButtonItem(systemItem: .done, primaryAction: UIAction { [weak self] _ in
            self?.handleSave()
        })

        navigationItem.rightBarButtonItem = doneButton
    }

    private func setupLayout() {
        view.addSubview(scrollView)
        scrollView.addSubview(contentView)
        contentView.addSubview(stackView)

        inputContainer.addSubview(textField)

        scrollView.snp.makeConstraints { $0.edges.equalToSuperview() }
        contentView.snp.makeConstraints {
            $0.edges.equalToSuperview()
            $0.width.equalToSuperview()
        }

        stackView.snp.makeConstraints {
            $0.top.equalToSuperview().offset(24)
            $0.leading.trailing.equalToSuperview().inset(20)
            $0.bottom.equalToSuperview().offset(-20)
        }

        inputContainer.snp.makeConstraints { $0.height.equalTo(56) }
        textField.snp.makeConstraints { $0.edges.equalToSuperview().inset(UIEdgeInsets(top: 0, left: 16, bottom: 0, right: 12)) }

        stackView.addArrangedSubview(inputContainer)
        stackView.addArrangedSubview(helperLabel)

        stackView.setCustomSpacing(8, after: inputContainer)
    }

    private func setupBindings() {
        textField.delegate = self
        textField.on(.editingChanged, handler: { [weak self] _ in
            self?.viewModel.inputText = self?.textField.text ?? ""
        })

        viewModel.$validationResult
            .receive(on: DispatchQueue.main)
            .sink { [weak self] result in
                self?.updateUI(for: result)
            }
            .store(in: &cancellables)

        viewModel.$isSubmitting
            .receive(on: DispatchQueue.main)
            .sink { [weak self] loading in
                self?.setLoading(loading)
            }
            .store(in: &cancellables)
    }

    private func updateUI(for result: HashtagEntity.Validator.ValidationResult) {
        let text = textField.text ?? ""

        let shouldShowError = !text.isEmpty && result != .valid

        UIView.animate(withDuration: 0.25) {
            if shouldShowError {
                self.inputContainer.layer.borderColor = UIColor.systemRed.withAlphaComponent(0.5).cgColor
                self.helperLabel.textColor = .systemRed
                self.helperLabel.text = result.message
            } else {
                self.inputContainer.layer.borderColor = UIColor.clear.cgColor
                self.helperLabel.textColor = .secondaryLabel
                self.helperLabel.text = "支持中文、英文、数字和下划线"
            }
            self.doneButton.isEnabled = self.viewModel.canSave
        }
    }

    private func setLoading(_ loading: Bool) {
        if loading {
            setRightBarButtonLoading()
        } else {
            restoreRightBarButton(doneButton)
        }
        textField.isEnabled = !loading
        doneButton.isEnabled = !loading
        navigationItem.leftBarButtonItem?.isEnabled = !loading
    }

    private func handleSave() {
        guard viewModel.canSave, !viewModel.isSubmitting else {
            if !viewModel.isSubmitting { shakeInput() }
            return
        }

        saveTask = Task {
            if await viewModel.submit() {
                if !Task.isCancelled {
                    self.dismiss(animated: true) { [weak self] in self?.onSuccess?() }
                }
            }
        }
    }

    private func showError(_ message: String) {
        helperLabel.text = message
        helperLabel.textColor = .systemRed
        shakeInput()
        UINotificationFeedbackGenerator().notificationOccurred(.error)
    }

    private func shakeInput() {
        let feedback = UINotificationFeedbackGenerator()
        feedback.notificationOccurred(.error)

        let animation = CAKeyframeAnimation(keyPath: "transform.translation.x")
        animation.timingFunction = CAMediaTimingFunction(name: .linear)
        animation.duration = 0.5
        animation.values = [-10, 10, -8, 8, -4, 4, 0]
        inputContainer.layer.add(animation, forKey: "shake")
    }
}

extension HashtagEditorViewController: UITextFieldDelegate {
    func textFieldShouldReturn(_ textField: UITextField) -> Bool {
        handleSave()
        return true
    }
}
